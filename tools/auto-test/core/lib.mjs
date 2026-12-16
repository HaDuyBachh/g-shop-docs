// Test harness: browser via Playwright (run inside the Playwright image by run.sh), DB via psql in the
// database container, ChatGPT faults via the fake's control API inside the backend container.
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { chromium } from '../node_modules/playwright/index.mjs';

const TOOL_DIR = fileURLToPath(new URL('..', import.meta.url)).replace(/\/$/, '');
export const BASE = process.env.AT_BASE_URL ?? 'http://localhost:3000';
export const SUITE = process.env.AT_SUITE ?? 'default';
export const OUT = process.env.AT_OUT ?? `${TOOL_DIR}/out/${SUITE}`;
mkdirSync(`${OUT}/shots`, { recursive: true });
mkdirSync(`${OUT}/files`, { recursive: true });

const DB_CONTAINER = process.env.AT_DB_CONTAINER ?? 'gpt-shop-database-1';
const BACKEND_CONTAINER = process.env.AT_BACKEND_CONTAINER ?? 'gpt-shop-backend-1';

/** The backend's DATABASE_URL, pointed at Postgres as seen from inside the database container. */
function databaseUrl() {
    if (process.env.AT_DB_URL) {
        return process.env.AT_DB_URL;
    }
    const backendUrl = execFileSync('docker', ['exec', BACKEND_CONTAINER, 'printenv', 'DATABASE_URL'], {
        encoding: 'utf8',
    }).trim();
    const url = new URL(backendUrl);
    url.hostname = '127.0.0.1';
    url.port = '5432';
    return url.toString();
}

const DB_URL = databaseUrl();
export const TEAM1 = 'fake-00000000-0000-4000-8000-000000000001';
export const TEAM2 = 'fake-00000000-0000-4000-8000-000000000002';

// Test logins: run.sh reads account.md at the workspace root and passes them
// as AT_ACCOUNTS="user:password,user:password".
export const PASSWORDS = Object.fromEntries(
    (process.env.AT_ACCOUNTS ?? '')
        .split(',')
        .filter(Boolean)
        .map((pair) => {
            const colon = pair.indexOf(':');
            return [pair.slice(0, colon), pair.slice(colon + 1)];
        }),
);

// ------------------------------------------------------------------ DB

export function sql(query) {
    const output = execFileSync(
        'docker',
        ['exec', DB_CONTAINER, 'psql', DB_URL, '-v', 'ON_ERROR_STOP=1', '-AtF', '\t', '-c', query],
        { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 },
    );
    return output
        .split('\n')
        .filter((line) => line !== '' && !/^(UPDATE|INSERT|DELETE|CREATE|DROP|DO)\b/.test(line))
        .map((line) => line.split('\t'));
}

export function one(query) {
    const rows = sql(query);
    return rows.length > 0 ? rows[0][0] : null;
}

export function salesOf(email) {
    return sql(`SELECT id, kind, days, seller_id FROM sales WHERE email_at_sale = '${email}' ORDER BY id`);
}

// ------------------------------------------------------------------ fake ChatGPT

export function fake(method, path, body) {
    const script = `
        const [method, path, body] = process.argv.slice(1);
        fetch('http://127.0.0.1:4010' + path, {
            method,
            headers: { 'content-type': 'application/json' },
            body: body || undefined,
        }).then(async (response) => console.log(JSON.stringify({ status: response.status, text: await response.text() })));
    `;
    const args = ['exec', BACKEND_CONTAINER, 'node', '-e', script, method, path];
    if (body !== undefined) {
        args.push(JSON.stringify(body));
    }
    const output = execFileSync('docker', args, { encoding: 'utf8' });
    const reply = JSON.parse(output.trim());
    try {
        reply.json = JSON.parse(reply.text);
    } catch {
        reply.json = null;
    }
    return reply;
}

export function addFault(fault) {
    return fake('POST', '/__fake/faults', fault).json;
}

export function clearFaults() {
    fake('DELETE', '/__fake/faults');
}

export function acceptInvite(accountId, email) {
    return fake('POST', `/__fake/accounts/${accountId}/accept`, { email });
}

// ------------------------------------------------------------------ browser

let browser = null;

export async function openBrowser() {
    browser = await chromium.launch();
    return browser;
}

export async function closeBrowser() {
    await browser?.close();
}

export async function login(username) {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: 'vi-VN' });
    const page = await context.newPage();
    await page.goto(`${BASE}/login`);
    await page.fill('#username', username);
    await page.fill('#password', PASSWORDS[username]);
    await page.click('button[type="submit"]');
    await page.waitForURL((url) => !url.pathname.startsWith('/login'), { timeout: 30000 });
    return page;
}

// ------------------------------------------------------------------ marking the steps on screenshots

// Steps done since the last screenshot of each page, drawn as light red boxes on the next screenshot
const pendingSteps = new WeakMap();

function stepsOf(page) {
    if (!pendingSteps.has(page)) {
        pendingSteps.set(page, []);
    }
    return pendingSteps.get(page);
}

/** Records a step on an element, to be boxed and listed on the next screenshot of this page. */
export function markStep(page, locator, label) {
    stepsOf(page).push({ locator, label });
}

/** A step with no element to box (for example "chờ 20 giây"): listed under the screenshot only. */
export function noteStep(page, label) {
    stepsOf(page).push({ locator: null, label });
}

export async function click(page, locator, label) {
    markStep(page, locator, label);
    await locator.click();
}

export async function fill(page, locator, value, label) {
    markStep(page, locator, label);
    await locator.fill(value);
}

export async function choose(page, locator, value, label) {
    markStep(page, locator, label);
    await locator.selectOption(value);
}

const MARK_STYLE = {
    border: '2px solid rgba(229, 57, 53, 0.55)',
    background: 'rgba(229, 57, 53, 0.07)',
    tag: 'rgba(229, 57, 53, 0.8)',
};

/**
 * Draws the pending steps on the page. Elements no longer on screen (a menu that closed, a page that
 * changed) get no box, but their step is still listed under the screenshot. Returns the step labels.
 */
async function drawSteps(page) {
    const steps = stepsOf(page).splice(0);
    const boxes = [];
    for (const [index, step] of steps.entries()) {
        if (!step.locator) {
            continue;
        }
        const target = step.locator.first();
        const visible = await target.isVisible().catch(() => false);
        const box = visible ? await target.boundingBox({ timeout: 800 }).catch(() => null) : null;
        if (box) {
            boxes.push({ number: index + 1, ...box });
        }
    }
    if (boxes.length > 0) {
        await page.evaluate(
            ({ boxes, style }) => {
                // A popover sits in the top layer, so the boxes show above an open <dialog> too
                const layer = document.createElement('div');
                layer.id = '__auto_test_marks';
                layer.setAttribute('popover', 'manual');
                layer.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;margin:0;padding:0;'
                    + 'border:0;background:transparent;overflow:visible;pointer-events:none;';
                for (const box of boxes) {
                    const frame = document.createElement('div');
                    frame.style.cssText = `position:fixed;left:${box.x - 4}px;top:${box.y - 4}px;`
                        + `width:${box.width + 8}px;height:${box.height + 8}px;border:${style.border};`
                        + `background:${style.background};border-radius:6px;box-sizing:border-box;`;
                    const tag = document.createElement('div');
                    tag.textContent = String(box.number);
                    tag.style.cssText = `position:absolute;left:-10px;top:-10px;min-width:18px;height:18px;`
                        + `border-radius:9px;background:${style.tag};color:#fff;font:bold 11px/18px Arial;`
                        + 'text-align:center;padding:0 4px;box-sizing:border-box;';
                    frame.appendChild(tag);
                    layer.appendChild(frame);
                }
                document.body.appendChild(layer);
                layer.showPopover();
            },
            { boxes, style: MARK_STYLE },
        );
    }
    return steps.map((step, index) => `${index + 1}. ${step.label}`);
}

async function clearDrawnSteps(page) {
    await page.evaluate(() => document.getElementById('__auto_test_marks')?.remove()).catch(() => {});
}

// ------------------------------------------------------------------ results

const RESULTS_FILE = `${OUT}/results.json`;
const results = existsSync(RESULTS_FILE) ? JSON.parse(readFileSync(RESULTS_FILE, 'utf8')) : {};

function save() {
    writeFileSync(RESULTS_FILE, JSON.stringify(results, null, 2));
}

/**
 * One test case. meta = { id, flow, screen, title, steps, data, expected }.
 * body(tc) runs it; tc.shot(page, caption) takes a screenshot with the steps done since the last one boxed in
 * light red and listed (see click / fill / choose / noteStep); tc.check(condition, text) records a check.
 */
export async function testCase(meta, body) {
    const record = { ...meta, shots: [], checks: [], status: 'Đạt', actual: '', error: null };
    results[meta.id] = record;
    let shotNumber = 0;
    const tc = {
        async shot(page, caption, options = {}) {
            shotNumber += 1;
            const file = `${meta.id}-${shotNumber}.png`;
            const steps = await drawSteps(page).catch(() => []);
            try {
                await page.screenshot({ path: `${OUT}/shots/${file}`, fullPage: options.fullPage ?? false });
            } finally {
                await clearDrawnSteps(page);
            }
            record.shots.push({ file, caption, steps });
        },
        check(condition, text) {
            record.checks.push({ ok: Boolean(condition), text });
            if (!condition) {
                record.status = 'Không đạt';
            }
        },
        actual(text) {
            record.actual = text;
        },
        /** Extra data for the sheet builder or a suite's post checks, e.g. a downloaded file. */
        attach(key, value) {
            record[key] = value;
        },
    };
    const started = Date.now();
    try {
        await body(tc);
    } catch (error) {
        record.status = 'Không đạt';
        record.error = String(error?.stack ?? error).slice(0, 1500);
        const pages = browser.contexts().flatMap((context) => context.pages());
        for (const page of pages) {
            await tc.shot(page, 'Màn hình lúc test dừng vì lỗi').catch(() => {});
        }
    } finally {
        clearFaults();
        record.seconds = Math.round((Date.now() - started) / 1000);
        save();
        const failed = record.checks.filter((check) => !check.ok).map((check) => check.text);
        console.log(`[${meta.id}] ${record.status} (${record.seconds}s) ${failed.join(' | ')} ${record.error ?? ''}`);
    }
    return record;
}
