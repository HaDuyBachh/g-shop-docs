// UI steps shared by the test cases.
import { BASE, sql, one, click, fill, choose, noteStep } from '../../core/lib.mjs';

export const RUN = process.env.RUN ?? 'r1';
export const SELLER = { owner: 1, fakeseller01: 3, fakeseller02: 4, fakeseller03: 5 };

export function mail(name) {
    return `${name}-${RUN}@example.test`;
}

export function sleep(milliseconds) {
    return new Promise((resolve) => setTimeout(resolve, milliseconds));
}

/** Navigates and waits until the page is hydrated (no request running), so clicks are handled by React. */
export async function go(page, url) {
    await page.goto(url);
    await page.waitForLoadState('networkidle', { timeout: 20000 }).catch(() => {});
}

async function waitFor(check, timeoutMs, what) {
    const deadline = Date.now() + timeoutMs;
    while (Date.now() < deadline) {
        const value = await check();
        if (value) {
            return value;
        }
        await sleep(500);
    }
    throw new Error(`Timed out waiting for ${what}`);
}

// ------------------------------------------------------------------ Mời khách

/** Fills the invite form. plan: '30' | '365' | number (Tự nhập). */
export async function fillInvite(page, emails, { team = 'FAKE Team 01', plan = '30' } = {}) {
    await go(page, `${BASE}/invite`);
    await fill(page, page.locator('textarea[name="emails"]'), emails.join('\n'), `Nhập email: ${emails.join(', ')}`);
    const value = await page.evaluate((teamName) => {
        const options = [...document.querySelectorAll('select[name="teamId"] option')];
        return options.find((option) => option.textContent.startsWith(teamName))?.value ?? '';
    }, team);
    await choose(page, page.locator('select[name="teamId"]'), value, `Chọn ${team}`);
    if (plan === '30' || plan === '365') {
        await click(page, page.locator('fieldset label', { hasText: `${plan} ngày` }), `Chọn gói ${plan} ngày`);
    } else {
        await click(page, page.locator('fieldset label', { hasText: 'Tự nhập' }), 'Chọn "Tự nhập"');
        await fill(page, page.locator('input[name="days"]'), String(plan), `Nhập ${plan} ngày`);
    }
}

export async function clickInvite(page, label = 'Bấm Mời') {
    await click(page, page.getByRole('button', { name: 'Mời', exact: true }), label);
}

/** Waits for "Kết quả mời n/n" (no longer "đang mời") and returns the result block text. */
export async function waitInviteResult(page, timeoutMs = 120000) {
    return waitFor(
        async () => {
            const text = await page.locator('main').innerText();
            const limited = text.match(/Bạn bấm Mời quá nhanh\. Thử lại sau (\d+) giây/);
            if (limited) {
                // The system limits how often Mời can be pressed: wait as told, then press again
                console.log(`  (giới hạn tần suất: chờ ${limited[1]} giây rồi bấm Mời lại)`);
                await sleep((Number(limited[1]) + 2) * 1000);
                await clickInvite(page, `Hệ thống báo bấm quá nhanh: chờ ${limited[1]} giây rồi bấm Mời lại`);
                await sleep(3000);
                return null;
            }
            const match = text.match(/Kết quả mời (\d+)\/(\d+)([^\n]*)/);
            if (!match || match[1] !== match[2] || match[3].includes('đang')) {
                return null;
            }
            const start = text.indexOf('Kết quả mời');
            const end = text.indexOf('Sắp hết hạn', start);
            return text.slice(start, end > 0 ? end : undefined).trim();
        },
        timeoutMs,
        'invite result',
    );
}

export async function invite(page, emails, options) {
    await fillInvite(page, emails, options);
    await clickInvite(page);
    return waitInviteResult(page);
}

// ------------------------------------------------------------------ Khách hàng

export async function openCustomer(page, email) {
    await go(page, `${BASE}/customers?q=${encodeURIComponent(email)}&view=all`);
    await page.locator(`button[aria-label="Thao tác với ${email}"]`).first().waitFor();
}

export async function openMenu(page, email, item) {
    await openCustomer(page, email);
    noteStep(page, `Tìm khách ${email} ở trang Khách hàng`);
    await click(page, page.locator(`button[aria-label="Thao tác với ${email}"]`).first(), 'Mở menu thao tác của khách');
    await click(page, page.getByRole('menuitem', { name: item, exact: true }), `Chọn "${item}"`);
    await page.locator('dialog[open]').waitFor();
    await sleep(400);
}

export async function dialogText(page) {
    return page
        .locator('dialog[open]')
        .innerText()
        .catch(() => '');
}

/** The result line "email: …" shown above the customer list once the job is done. */
export async function waitBanner(page, email, timeoutMs = 120000) {
    return waitFor(
        async () => {
            const text = await page.locator('main').innerText();
            const line = text.split('\n').find((row) => row.startsWith(`${email}: `));
            return line ?? null;
        },
        timeoutMs,
        `result line of ${email}`,
    );
}

export async function confirmDialog(page, label) {
    await click(page, page.locator('dialog[open]').getByRole('button', { name: label, exact: true }), `Bấm "${label}"`);
}

export async function changeEmail(page, oldEmail, newEmail, { shot } = {}) {
    await openMenu(page, oldEmail, 'Đổi email');
    await fill(page, page.locator('input[placeholder="email-moi@gmail.com"]'), newEmail, `Nhập email mới ${newEmail}`);
    if (shot) {
        await shot(page);
    }
    const label = await page
        .locator('dialog[open] button')
        .filter({ hasText: /^(Đổi email|Gửi yêu cầu|Gỡ email cũ rồi đổi)$/ })
        .first()
        .innerText();
    await confirmDialog(page, label);
    return { label };
}

export async function sell(page, email, action, { shot } = {}) {
    const item = action === 'renew' ? 'Gia hạn' : 'Mua lại';
    await openMenu(page, email, item);
    if (shot) {
        await shot(page);
    }
    await confirmDialog(page, item);
    return waitBanner(page, email);
}

export async function removeCustomer(page, email) {
    await openMenu(page, email, 'Gỡ khỏi Team');
    await confirmDialog(page, 'Gỡ khách');
    return waitBanner(page, email);
}

// ------------------------------------------------------------------ Kết toán

export async function openSellerSettlement(page, sellerId, { closeDialog = false } = {}) {
    const suffix = closeDialog ? '?dong-ky=1' : '';
    await go(page, `${BASE}/settlements/${sellerId}${suffix}`);
    await page.locator('main h1, main h2').first().waitFor();
    if (closeDialog) {
        await page.locator('dialog[open]').waitFor({ timeout: 15000 });
        await sleep(400);
    }
}

export async function mainText(page) {
    return page.locator('main').innerText();
}

/**
 * Clicks Xác nhận đóng kỳ, waits until the button is no longer busy, then reads the outcome:
 * dialog gone (closed) or the error line in the dialog. Returns how long it took.
 */
export async function confirmClose(page) {
    const started = Date.now();
    await confirmDialog(page, 'Xác nhận đóng kỳ');
    await sleep(300);
    const outcome = await waitFor(
        async () => {
            const isOpen = await page.locator('dialog[open]').count();
            if (isOpen === 0) {
                return { closed: true, text: await mainText(page) };
            }
            const busy = await page.locator('dialog[open] button', { hasText: 'Đang đóng kỳ' }).count();
            if (busy > 0) {
                return null;
            }
            const alert = await page
                .locator('dialog[open] [role="alert"]')
                .innerText()
                .catch(() => '');
            return alert ? { closed: false, text: alert } : null;
        },
        90000,
        'close period',
    );
    outcome.seconds = (Date.now() - started) / 1000;
    return outcome;
}

// ------------------------------------------------------------------ DB facts

/** Unsettled sales and days of a seller, as the settlement rules count them (never test sales). */
export function unsettled(sellerId) {
    const [row] = sql(`
        SELECT count(*), coalesce(sum(days), 0)
        FROM sales s
        WHERE s.seller_id = ${sellerId}
          AND NOT s.is_test
          AND NOT EXISTS (SELECT 1 FROM settlement_period_items i WHERE i.sale_id = s.id)
    `);
    return { count: Number(row[0]), days: Number(row[1]) };
}

export function periodsOf(sellerId) {
    return sql(`
        SELECT code, status, total_sales, total_days
        FROM settlement_periods WHERE seller_id = ${sellerId} ORDER BY id
    `).map(([code, status, sales, days]) => ({ code, status, sales: Number(sales), days: Number(days) }));
}

export function lastPeriod(sellerId) {
    const periods = periodsOf(sellerId);
    return periods[periods.length - 1] ?? null;
}

export function periodOfSale(saleId) {
    return one(`
        SELECT p.code FROM settlement_period_items i JOIN settlement_periods p ON p.id = i.period_id
        WHERE i.sale_id = ${saleId}
    `);
}

export function memberOf(email) {
    const rows = sql(`
        SELECT id, sale_status, seat_state, expires_at, owner_user_id, previous_member_id
        FROM members WHERE email = '${email}' ORDER BY id DESC LIMIT 1
    `);
    if (rows.length === 0) {
        return null;
    }
    const [id, saleStatus, seatState, expiresAt, ownerUserId, previousId] = rows[0];
    return { id, saleStatus, seatState, expiresAt, ownerUserId, previousId };
}

// ------------------------------------------------------------------ simulated DB failures

/** A trigger that makes one insert fail, as if the DB broke at that moment. Removed by dropFailure. */
export function failInsert(table, condition) {
    const name = `tc_fail_${table}`;
    sql(`
        CREATE OR REPLACE FUNCTION tc_simulated_failure() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'tc: simulated DB failure';
        END $$;
        DROP TRIGGER IF EXISTS ${name} ON ${table};
        CREATE TRIGGER ${name} BEFORE INSERT ON ${table}
            FOR EACH ROW ${condition ? `WHEN (${condition})` : ''} EXECUTE FUNCTION tc_simulated_failure();
    `);
}

export function dropFailure(table) {
    sql(`DROP TRIGGER IF EXISTS tc_fail_${table} ON ${table}`);
}
