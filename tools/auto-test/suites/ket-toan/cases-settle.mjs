// Luồng Kết toán (KT): đóng kỳ, sự cố khi đóng kỳ, điều chỉnh, mở lại, thanh toán, quá 5000 lượt.
import { testCase, salesOf, sql, one, BASE, OUT, click, fill } from '../../core/lib.mjs';
import {
    go, mail, RUN, SELLER, sleep, invite, changeEmail, waitBanner, removeCustomer, unsettled, periodsOf, lastPeriod,
    periodOfSale, openSellerSettlement, confirmClose, confirmDialog, mainText, failInsert, dropFailure,
} from './steps.mjs';
import { mkdirSync } from 'node:fs';

const FLOW = 'Kết toán';
const S2 = SELLER.fakeseller02;

function saleIdOf(email) {
    return salesOf(email)[0]?.[0] ?? null;
}

function unsettledAdjustments(sellerId) {
    const [row] = sql(`
        SELECT count(*), coalesce(sum(days), 0) FROM sale_adjustments a
        WHERE a.seller_id = ${sellerId}
          AND NOT EXISTS (SELECT 1 FROM settlement_period_items i WHERE i.adjustment_id = a.id)
    `);
    return { count: Number(row[0]), days: Number(row[1]) };
}

function expectedCode(sellerUsername, sellerId) {
    const next = Number(one(`SELECT coalesce(max(seller_number), 0) + 1 FROM settlement_periods WHERE seller_id = ${sellerId}`));
    return `${sellerUsername}_KetToan_KY${String(next).padStart(4, '0')}`;
}

async function openPeriod(page, code) {
    await go(page, `${BASE}/settlements/periods/${code}`);
    await page.locator('main h1, main h2').first().waitFor();
}

async function adjust(page, email, days, reason) {
    const row = page.locator('tr', { hasText: email }).first();
    await click(page, row.getByRole('button', { name: 'Điều chỉnh' }), `Bấm "Điều chỉnh" ở lượt của ${email}`);
    await page.locator('dialog[open]').waitFor();
    await fill(page, page.locator('dialog[open] input[placeholder="Ví dụ: -3285"]'), String(days), `Nhập ${days} ngày`);
    await fill(page, page.locator('dialog[open] [placeholder="Ví dụ: gõ nhầm 3650 thay vì 365 ngày"]'), reason,
        'Nhập lý do');
    await confirmDialog(page, 'Tạo dòng điều chỉnh');
    for (let i = 0; i < 40; i += 1) {
        await sleep(500);
        if ((await page.locator('dialog[open]').count()) === 0) {
            return { ok: true, text: '' };
        }
        const alert = await page.locator('dialog[open] [role="alert"]').innerText().catch(() => '');
        if (alert) {
            return { ok: false, text: alert };
        }
    }
    throw new Error('Adjustment dialog did not finish');
}

async function reasonDialog(page, buttonName, placeholder, reason, confirmLabel) {
    await click(page, page.getByRole('button', { name: buttonName, exact: true }), `Bấm "${buttonName}"`);
    await page.locator('dialog[open]').waitFor();
    await fill(page, page.locator(`dialog[open] [placeholder="${placeholder}"]`), reason, 'Nhập lý do');
    await confirmDialog(page, confirmLabel);
    for (let i = 0; i < 40; i += 1) {
        await sleep(500);
        if ((await page.locator('dialog[open]').count()) === 0) {
            return { ok: true, text: '' };
        }
        const alert = await page.locator('dialog[open] [role="alert"]').innerText().catch(() => '');
        if (alert) {
            return { ok: false, text: alert };
        }
    }
    throw new Error(`${buttonName} dialog did not finish`);
}

export async function settleCases({ seller, owner, names }) {
    // ------------------------------------------------------------------ bảng
    await testCase({
        id: 'KT01', flow: FLOW, screen: 'Kết toán (bảng)', title: 'Bảng kết toán khớp sổ lượt bán',
        steps: 'Owner mở Kết toán; đối chiếu dòng Seller 02 với sổ lượt bán trong DB',
        data: 'Seller 02 sau các case MK, GH, DE',
        expected: 'Số ngày và số lượt chưa kết toán của Seller 02 đúng bằng tổng các lượt chưa vào kỳ (không đếm từ khách)',
    }, async (tc) => {
        const facts = unsettled(S2);
        await go(owner, `${BASE}/settlements`);
        const cells = await owner.locator('tr', { hasText: 'fakeseller02' }).first().locator('td').allInnerTexts();
        await tc.shot(owner, 'Bảng kết toán: dòng Seller 02');
        const shownDays = Number(cells[2].replace(/\D/g, ''));
        const shownCount = Number(cells[3].replace(/\D/g, ''));
        tc.check(shownDays === facts.days && shownCount === facts.count, 'Bảng khớp DB');
        tc.actual(`Bảng: ${shownDays} ngày, ${shownCount} lượt; DB: ${facts.days} ngày, ${facts.count} lượt`);
    });

    await testCase({
        id: 'KT02', flow: FLOW, screen: 'Kết toán (Seller)', title: 'Seller chỉ xem của mình, không đóng kỳ',
        steps: 'Seller 02 mở Kết toán; mở thử trang kết toán của Seller 01 (/settlements/3)',
        data: 'fakeseller02',
        expected: 'Chỉ thấy dòng của mình, không có nút Đóng kỳ; trang của Seller 01 báo không có quyền',
    }, async (tc) => {
        await go(seller, `${BASE}/settlements`);
        const text = await mainText(seller);
        const closeButtons = await seller.getByRole('link', { name: 'Đóng kỳ' }).count()
            + await seller.getByRole('button', { name: 'Đóng kỳ' }).count();
        await tc.shot(seller, 'Seller 02: chỉ một dòng của mình, không có nút Đóng kỳ');
        await go(seller, `${BASE}/settlements/3`);
        await sleep(1500);
        const other = await mainText(seller);
        await tc.shot(seller, 'Seller 02 mở trang của Seller 01: bị chặn');
        tc.check(!text.includes('fakeseller01') && closeButtons === 0, 'Không thấy người khác, không có Đóng kỳ');
        tc.check(!other.includes('kt-a@example.test'), 'Không xem được lượt của Seller 01');
        tc.actual(`Thấy Seller 01: ${text.includes('fakeseller01')}; nút Đóng kỳ: ${closeButtons}; trang Seller 01: `
            + `${other.split('\n').slice(0, 3).join(' ')}`);
    });

    // ------------------------------------------------------------------ đóng kỳ bình thường
    let firstCode = null;
    await testCase({
        id: 'KT03', flow: FLOW, screen: 'Kết toán (bảng → chi tiết)', title: 'Đóng kỳ bình thường từ nút trên bảng',
        steps: 'Owner bấm "Đóng kỳ" ở dòng Seller 02 → trang chi tiết mở hộp xác nhận → "Xác nhận đóng kỳ"',
        data: 'Toàn bộ lượt chưa kết toán của Seller 02',
        expected: 'Hộp xác nhận hiện đủ tổng lượt, tổng ngày và danh sách; đóng xong tạo kỳ '
            + 'fakeseller02_KetToan_KY000n chứa đúng các lượt đó, số chưa kết toán về 0, nút Đóng kỳ trên bảng mờ',
    }, async (tc) => {
        const before = unsettled(S2);
        const code = expectedCode('fakeseller02', S2);
        await go(owner, `${BASE}/settlements`);
        await click(owner, owner.locator('tr', { hasText: 'fakeseller02' }).first().getByRole('link', { name: 'Đóng kỳ' }),
            'Bấm "Đóng kỳ" ở dòng fakeseller02');
        await owner.waitForURL(/dong-ky=1/);
        await owner.locator('dialog[open]').waitFor({ timeout: 15000 });
        await sleep(600);
        const dialog = await owner.locator('dialog[open]').innerText();
        await tc.shot(owner, 'Hộp xác nhận đóng kỳ: tổng lượt, tổng ngày, danh sách');
        const result = await confirmClose(owner);
        await tc.shot(owner, 'Đóng xong: báo mã kỳ, không còn lượt chưa kết toán');
        const period = lastPeriod(S2);
        await go(owner, `${BASE}/settlements`);
        const disabled = await owner.locator('tr', { hasText: 'fakeseller02' }).first()
            .getByRole('button', { name: 'Đóng kỳ' }).isDisabled().catch(() => false);
        await tc.shot(owner, 'Bảng: Seller 02 còn 0 lượt, nút Đóng kỳ mờ');
        firstCode = period?.code;
        tc.check(dialog.includes(String(before.count)), 'Hộp xác nhận có tổng lượt');
        tc.check(result.closed && period?.code === code, `Tạo kỳ ${code}`);
        tc.check(period?.sales === before.count && period?.days === before.days, 'Kỳ đúng tổng lượt và ngày');
        tc.check(unsettled(S2).count === 0, 'Chưa kết toán về 0');
        tc.check(disabled, 'Nút Đóng kỳ mờ khi không còn lượt');
        tc.actual(`Kỳ ${period?.code}: ${period?.sales} lượt, ${period?.days} ngày (trước khi đóng ${before.count}/${before.days}); `
            + `chưa kết toán còn ${unsettled(S2).count}; nút mờ: ${disabled}`);
    });

    await testCase({
        id: 'KT04', flow: FLOW, screen: 'Kết toán (kỳ)', title: 'Sau khi đóng kỳ: khách đổi email và khách bị gỡ',
        steps: 'Seller 02 đổi email khách MK01, gỡ khách MK13 (cả hai thuộc kỳ vừa đóng); Owner mở trang kỳ',
        data: `${names.mk01} → ${mail('mk01b')}; gỡ ${names.mk13}`,
        expected: 'Tổng lượt, tổng ngày của kỳ không đổi; trang kỳ vẫn ghi email lúc ADD, thêm "Đã đổi email, nay là …" '
            + 'và trạng thái "Đã gỡ"; không tạo lượt mới',
    }, async (tc) => {
        const before = lastPeriod(S2);
        const itemsBefore = one(`SELECT count(*) FROM settlement_period_items i JOIN settlement_periods p
            ON p.id = i.period_id WHERE p.code = '${firstCode}'`);
        await changeEmail(seller, names.mk01, mail('mk01b'));
        const changed = await waitBanner(seller, names.mk01);
        const removed = await removeCustomer(seller, names.mk13);
        await openPeriod(owner, firstCode);
        await owner.locator('tr', { hasText: names.mk01 }).first().scrollIntoViewIfNeeded();
        await tc.shot(owner, 'Trang kỳ: lượt của khách đã đổi email');
        await owner.locator('tr', { hasText: names.mk13 }).first().scrollIntoViewIfNeeded();
        await tc.shot(owner, 'Trang kỳ: lượt của khách đã bị gỡ');
        const after = periodsOf(S2).find((period) => period.code === firstCode);
        const itemsAfter = one(`SELECT count(*) FROM settlement_period_items i JOIN settlement_periods p
            ON p.id = i.period_id WHERE p.code = '${firstCode}'`);
        const text = await mainText(owner);
        tc.check(after.sales === before.sales && after.days === before.days && itemsAfter === itemsBefore,
            'Tổng và danh sách của kỳ không đổi');
        tc.check(text.includes(`nay là: ${mail('mk01b')}`), 'Hiện email mới trên lượt cũ');
        tc.check(salesOf(mail('mk01b')).length === 0, 'Không tạo lượt mới');
        tc.actual(`${changed}; ${removed}; kỳ ${before.sales}/${before.days} → ${after.sales}/${after.days}, `
            + `dòng ${itemsBefore} → ${itemsAfter}`);
    });

    await testCase({
        id: 'KT05', flow: FLOW, screen: 'Kết toán (kỳ)', title: 'Xuất Excel kỳ đã đóng',
        steps: 'Owner bấm "Xuất Excel" ở trang kỳ',
        data: firstCode ?? '',
        expected: 'File <mã kỳ>.xlsx; mỗi lượt 1 dòng, số dòng = tổng lượt của kỳ; tổng ngày khớp kỳ; '
            + 'cột "Email hiện tại (đổi từ email lúc ADD, cùng lượt)" ghi email mới',
    }, async (tc) => {
        await openPeriod(owner, firstCode);
        const [download] = await Promise.all([
            owner.waitForEvent('download'),
            click(owner, owner.getByRole('button', { name: 'Xuất Excel' }), 'Bấm "Xuất Excel"'),
        ]);
        mkdirSync(`${OUT}/files`, { recursive: true });
        const name = download.suggestedFilename();
        await download.saveAs(`${OUT}/files/${name}`);
        await tc.shot(owner, 'Trang kỳ sau khi bấm Xuất Excel');
        tc.check(name === `${firstCode}.xlsx`, 'Tên file = mã kỳ');
        tc.actual(`File ${name}`);
        tc.attach('excel', { file: `${OUT}/files/${name}`, code: firstCode });
    });

    // ------------------------------------------------------------------ hai tab cùng đóng
    await testCase({
        id: 'KT06', flow: FLOW, screen: 'Kết toán (chi tiết)', title: 'Sự cố: hai tab cùng bấm Xác nhận đóng kỳ',
        steps: 'Seller 02 bán 1 lượt; Owner mở hộp xác nhận ở 2 tab; tab 1 xác nhận, rồi tab 2 xác nhận',
        data: mail('kt06'),
        expected: 'Tab 1 đóng được; tab 2 báo "Kỳ đã được đóng", không tạo kỳ thứ hai, không lượt nào nằm 2 kỳ',
    }, async (tc) => {
        await invite(seller, [mail('kt06')]);
        const tabTwo = await owner.context().newPage();
        await openSellerSettlement(owner, S2, { closeDialog: true });
        await openSellerSettlement(tabTwo, S2, { closeDialog: true });
        const periodsBefore = periodsOf(S2).length;
        const first = await confirmClose(owner);
        const second = await confirmClose(tabTwo);
        await tc.shot(tabTwo, 'Tab 2: "Kỳ đã được đóng"');
        await tc.shot(owner, 'Tab 1: đóng thành công');
        await tabTwo.close();
        const periodsAfter = periodsOf(S2).length;
        const duplicated = one(`SELECT count(*) FROM (SELECT sale_id FROM settlement_period_items
            WHERE sale_id IS NOT NULL GROUP BY sale_id HAVING count(*) > 1) d`);
        tc.check(first.closed, 'Tab 1 đóng được');
        tc.check(second.text.includes('Kỳ đã được đóng'), 'Tab 2 báo "Kỳ đã được đóng"');
        tc.check(periodsAfter === periodsBefore + 1, 'Chỉ tạo 1 kỳ');
        tc.check(duplicated === '0', 'Không lượt nào nằm 2 kỳ');
        tc.actual(`Tab 1: ${first.closed ? 'đóng được' : first.text}; tab 2: ${second.text.includes('Kỳ đã được đóng') ? 'Kỳ đã được đóng' : second.text.slice(0, 200)}; `
            + `số kỳ ${periodsBefore} → ${periodsAfter}; lượt trùng kỳ: ${duplicated}`);
    });

    // ------------------------------------------------------------------ có thay đổi trong lúc đang xác nhận
    await testCase({
        id: 'KT07', flow: FLOW, screen: 'Kết toán (chi tiết), Mời khách',
        title: 'Sự cố: có lượt bán mới trong lúc Owner đang mở hộp xác nhận',
        steps: 'Seller 02 bán lượt A; Owner mở hộp xác nhận (thấy A); Seller bán thêm lượt B; Owner xác nhận',
        data: `A = ${mail('kt07a')}, B = ${mail('kt07b')}`,
        expected: 'Kỳ chỉ chốt đúng danh sách đã hiện (A); B vẫn "Chưa kết toán", vào kỳ sau',
    }, async (tc) => {
        await invite(seller, [mail('kt07a')]);
        await openSellerSettlement(owner, S2, { closeDialog: true });
        await tc.shot(owner, 'Owner mở hộp xác nhận: chỉ có lượt A');
        await invite(seller, [mail('kt07b')]);
        await tc.shot(seller, 'Trong lúc đó Seller bán thêm lượt B');
        const result = await confirmClose(owner);
        await sleep(1000);
        await tc.shot(owner, 'Sau khi đóng: lượt B vẫn "Chưa kết toán"', { fullPage: true });
        const code = lastPeriod(S2).code;
        const periodA = periodOfSale(saleIdOf(mail('kt07a')));
        const periodB = periodOfSale(saleIdOf(mail('kt07b')));
        tc.check(result.closed && periodA === code, 'A vào kỳ vừa đóng');
        tc.check(periodB === null, 'B chưa kết toán');
        tc.actual(`Kỳ ${code}; A thuộc ${periodA}; B thuộc ${periodB ?? 'chưa kết toán'}`);
    });

    await testCase({
        id: 'KT08', flow: FLOW, screen: 'Kết toán (chi tiết), Khách hàng',
        title: 'Sự cố: khách đổi email trong lúc Owner đang mở hộp xác nhận',
        steps: 'Owner mở hộp xác nhận (có lượt B của KT07); Seller đổi email khách B; Owner xác nhận; mở trang kỳ',
        data: `${mail('kt07b')} → ${mail('kt07c')}`,
        expected: 'Đóng kỳ thành công; lượt B vào kỳ với email lúc ADD, số ngày không đổi; trang kỳ hiện '
            + '"Đã đổi email, nay là …"; không có lượt mới cho email mới',
    }, async (tc) => {
        await openSellerSettlement(owner, S2, { closeDialog: true });
        await tc.shot(owner, 'Owner mở hộp xác nhận: lượt B (email cũ)');
        await changeEmail(seller, mail('kt07b'), mail('kt07c'));
        const line = await waitBanner(seller, mail('kt07b'));
        await tc.shot(seller, 'Trong lúc đó Seller đổi email khách B');
        const result = await confirmClose(owner);
        const code = lastPeriod(S2).code;
        await openPeriod(owner, code);
        await tc.shot(owner, 'Trang kỳ: lượt B ghi email lúc ADD, kèm email mới');
        const text = await mainText(owner);
        const periodB = periodOfSale(saleIdOf(mail('kt07b')));
        tc.check(result.closed && periodB === code, 'Lượt B vào kỳ');
        tc.check(salesOf(mail('kt07c')).length === 0, 'Không có lượt cho email mới');
        tc.check(text.includes(`nay là: ${mail('kt07c')}`), 'Trang kỳ hiện email mới');
        tc.check(lastPeriod(S2).days === Number(salesOf(mail('kt07b'))[0][2]), 'Số ngày của kỳ = số ngày đã bán');
        tc.actual(`${line}; kỳ ${code} ${lastPeriod(S2).sales} lượt ${lastPeriod(S2).days} ngày; B thuộc ${periodB}`);
    });

    const tabTwo = await owner.context().newPage();
    await testCase({
        id: 'KT09', flow: FLOW, screen: 'Kết toán (chi tiết)',
        title: 'Sự cố: Owner tạo dòng điều chỉnh ở tab khác trong lúc đang mở hộp xác nhận',
        steps: 'Seller bán lượt C; Owner tab 1 mở hộp xác nhận; tab 2 tạo dòng điều chỉnh −10 ngày cho C; tab 1 xác nhận',
        data: `${mail('kt09')}; điều chỉnh −10 ngày`,
        expected: 'Kỳ chỉ chốt lượt C (danh sách đã hiện); dòng điều chỉnh không vào kỳ này mà chờ kỳ sau',
    }, async (tc) => {
        await invite(seller, [mail('kt09')]);
        await openSellerSettlement(owner, S2, { closeDialog: true });
        await openSellerSettlement(tabTwo, S2);
        const adjusted = await adjust(tabTwo, mail('kt09'), -10, 'TC KT09: tạo trong lúc đang đóng kỳ');
        await tc.shot(tabTwo, 'Tab 2: đã tạo dòng điều chỉnh −10 ngày');
        const result = await confirmClose(owner);
        await sleep(1000);
        await tc.shot(owner, 'Tab 1 sau khi đóng: dòng điều chỉnh vẫn chờ kỳ sau', { fullPage: true });
        const code = lastPeriod(S2).code;
        const waiting = unsettledAdjustments(S2);
        tc.check(adjusted.ok, 'Tạo được dòng điều chỉnh');
        tc.check(result.closed && periodOfSale(saleIdOf(mail('kt09'))) === code, 'Lượt C vào kỳ');
        tc.check(waiting.count === 1 && waiting.days === -10, 'Dòng điều chỉnh chờ kỳ sau');
        tc.check(lastPeriod(S2).days === 30, 'Kỳ = 30 ngày (không trừ điều chỉnh)');
        tc.actual(`Kỳ ${code}: ${lastPeriod(S2).sales} lượt, ${lastPeriod(S2).days} ngày; điều chỉnh chờ: `
            + `${waiting.count} dòng, ${waiting.days} ngày`);
    });

    await testCase({
        id: 'KT10', flow: FLOW, screen: 'Kết toán (chi tiết)', title: 'Sự cố: DB lỗi giữa lúc đóng kỳ',
        steps: 'Seller bán lượt D; gắn trigger làm lệnh ghi dòng của kỳ bị lỗi; Owner xác nhận đóng kỳ; '
            + 'gỡ trigger, bấm xác nhận lại',
        data: `${mail('kt10')}; DB giả lỗi: trigger BEFORE INSERT ON settlement_period_items`,
        expected: 'Lần 1 báo "Hệ thống đang bận", không tạo kỳ nào, không lượt nào bị chốt (rollback cả giao dịch). '
            + 'Lần 2 đóng đủ lượt D và dòng điều chỉnh của KT09',
    }, async (tc) => {
        await invite(seller, [mail('kt10')]);
        const periodsBefore = periodsOf(S2).length;
        const before = unsettled(S2);
        await openSellerSettlement(owner, S2, { closeDialog: true });
        failInsert('settlement_period_items');
        let first;
        try {
            first = await confirmClose(owner);
        } finally {
            dropFailure('settlement_period_items');
        }
        await tc.shot(owner, 'Lần 1: báo lỗi, hộp xác nhận vẫn mở');
        const periodsMiddle = periodsOf(S2).length;
        const middle = unsettled(S2);
        const second = await confirmClose(owner);
        await tc.shot(owner, 'Lần 2: đóng thành công');
        const period = lastPeriod(S2);
        tc.check(!first.closed, 'Lần 1 không đóng được');
        tc.check(periodsMiddle === periodsBefore && middle.count === before.count, 'Không tạo kỳ, không chốt lượt nào');
        tc.check(second.closed && period.sales === 1 && period.days === 20, 'Lần 2: 1 lượt, 30 − 10 = 20 ngày');
        tc.check(unsettledAdjustments(S2).count === 0, 'Dòng điều chỉnh đã vào kỳ');
        tc.actual(`Lần 1: ${first.text}; số kỳ ${periodsBefore} → ${periodsMiddle}, chưa kết toán ${before.count} → `
            + `${middle.count}; lần 2: kỳ ${period.code} ${period.sales} lượt ${period.days} ngày`);
    });

    // ------------------------------------------------------------------ điều chỉnh sau khi đóng
    const periodOfKt07 = periodOfSale(saleIdOf(mail('kt07a')));
    await testCase({
        id: 'KT11', flow: FLOW, screen: 'Kết toán (kỳ)', title: 'Điều chỉnh lượt đã nằm trong kỳ đã đóng',
        steps: 'Owner mở kỳ chứa lượt A (KT07), tạo dòng điều chỉnh +5 ngày',
        data: `${mail('kt07a')}; +5 ngày`,
        expected: 'Kỳ cũ không đổi; dòng điều chỉnh nằm ở "chưa kết toán", vào kỳ đóng kế tiếp',
    }, async (tc) => {
        const before = periodsOf(S2).find((period) => period.code === periodOfKt07);
        await openPeriod(owner, periodOfKt07);
        const adjusted = await adjust(owner, mail('kt07a'), 5, 'TC KT11: thiếu 5 ngày');
        await sleep(800);
        await tc.shot(owner, 'Đã tạo điều chỉnh +5 ngày cho lượt đã chốt');
        await openSellerSettlement(owner, S2);
        await tc.shot(owner, 'Trang chi tiết: dòng điều chỉnh chờ kỳ sau', { fullPage: true });
        const after = periodsOf(S2).find((period) => period.code === periodOfKt07);
        const waiting = unsettledAdjustments(S2);
        tc.check(adjusted.ok, 'Tạo được điều chỉnh');
        tc.check(after.days === before.days && after.sales === before.sales, 'Kỳ cũ không đổi');
        tc.check(waiting.count === 1 && waiting.days === 5, 'Điều chỉnh chờ kỳ sau');
        tc.actual(`Kỳ ${periodOfKt07}: ${before.days} → ${after.days} ngày; chờ kỳ sau: ${waiting.count} dòng ${waiting.days} ngày`);
    });

    await testCase({
        id: 'KT12', flow: FLOW, screen: 'Kết toán (kỳ)', title: 'Điều chỉnh làm lượt xuống dưới 0 ngày',
        steps: 'Owner tạo điều chỉnh −100 ngày cho lượt A (30 + 5 ngày)',
        data: `${mail('kt07a')}; −100 ngày`,
        expected: 'Bị chặn, báo không được dưới 0 ngày; không tạo dòng điều chỉnh',
    }, async (tc) => {
        const before = unsettledAdjustments(S2).count;
        await openPeriod(owner, periodOfKt07);
        const adjusted = await adjust(owner, mail('kt07a'), -100, 'TC KT12: thử trừ quá');
        await tc.shot(owner, 'Bị chặn: lượt không được dưới 0 ngày');
        await owner.keyboard.press('Escape');
        tc.check(!adjusted.ok, 'Bị chặn');
        tc.check(unsettledAdjustments(S2).count === before, 'Không tạo dòng điều chỉnh');
        tc.actual(`Thông báo: ${adjusted.text}`);
    });

    // ------------------------------------------------------------------ mở lại, thanh toán
    await testCase({
        id: 'KT13', flow: FLOW, screen: 'Kết toán (kỳ)', title: 'Mở lại kỳ gần nhất rồi đóng lại',
        steps: 'Owner mở kỳ gần nhất (KT10), bấm "Mở lại kỳ", nhập lý do; sau đó đóng kỳ lại',
        data: 'Lý do: TC KT13 đóng nhầm',
        expected: 'Kỳ thành "Đã hủy do mở lại", tổng 0, mã giữ để tra cứu; các dòng trở về chưa kết toán; '
            + 'đóng lại tạo kỳ mới với mã mới chứa đủ các dòng',
    }, async (tc) => {
        const target = lastPeriod(S2);
        await openPeriod(owner, target.code);
        const reopened = await reasonDialog(owner, 'Mở lại kỳ', 'Ví dụ: đóng nhầm, thiếu lượt', 'TC KT13 đóng nhầm', 'Mở lại kỳ');
        await sleep(1000);
        await tc.shot(owner, 'Kỳ đã hủy do mở lại, tổng về 0');
        const cancelled = periodsOf(S2).find((period) => period.code === target.code);
        const back = unsettled(S2);
        const code = expectedCode('fakeseller02', S2);
        await openSellerSettlement(owner, S2, { closeDialog: true });
        await tc.shot(owner, 'Đóng lại: hộp xác nhận có lại các dòng');
        const result = await confirmClose(owner);
        const again = lastPeriod(S2);
        tc.check(reopened.ok && cancelled.status === 'cancelled_reopen' && cancelled.days === 0, 'Kỳ cũ hủy, tổng 0');
        tc.check(back.count === target.sales, 'Lượt trở về chưa kết toán');
        tc.check(result.closed && again.code === code && again.code !== target.code, 'Đóng lại ra mã mới');
        tc.check(again.days === target.days + 5, 'Kỳ mới gồm cả điều chỉnh +5 của KT11');
        tc.actual(`Kỳ ${target.code} → ${cancelled.status}, ${cancelled.days} ngày; đóng lại: ${again.code} `
            + `${again.sales} lượt ${again.days} ngày`);
    });

    await testCase({
        id: 'KT14', flow: FLOW, screen: 'Kết toán (kỳ)', title: 'Sự cố: tab cũ bấm Mở lại kỳ sau khi đã có kỳ mới hơn',
        steps: 'Tab 1 mở trang kỳ gần nhất (thấy nút Mở lại); tab 2 đóng kỳ mới cho lượt E; tab 1 bấm Mở lại',
        data: `E = ${mail('kt14')}`,
        expected: 'Tab 1 bị chặn: "Chỉ mở lại được kỳ gần nhất của người bán này"; kỳ cũ giữ nguyên "Đã đóng"',
    }, async (tc) => {
        const older = lastPeriod(S2);
        await invite(seller, [mail('kt14')]);
        await openPeriod(owner, older.code);
        await openSellerSettlement(tabTwo, S2, { closeDialog: true });
        await confirmClose(tabTwo);
        const reopened = await reasonDialog(owner, 'Mở lại kỳ', 'Ví dụ: đóng nhầm, thiếu lượt', 'TC KT14', 'Mở lại kỳ');
        await tc.shot(owner, 'Tab 1 bị chặn: không phải kỳ gần nhất');
        await owner.keyboard.press('Escape');
        const status = periodsOf(S2).find((period) => period.code === older.code).status;
        tc.check(!reopened.ok && reopened.text.includes('kỳ gần nhất'), 'Bị chặn đúng lý do');
        tc.check(status === 'closed', 'Kỳ cũ vẫn "Đã đóng"');
        tc.actual(`Thông báo: ${reopened.text}; kỳ ${older.code}: ${status}`);
    });

    await testCase({
        id: 'KT15', flow: FLOW, screen: 'Kết toán (kỳ)', title: 'Sự cố: kỳ vừa được đánh dấu thanh toán ở tab khác',
        steps: 'Tab 1 mở kỳ gần nhất; tab 2 bấm "Đã thanh toán"; tab 1 bấm Mở lại; sau đó bỏ đánh dấu (có lý do)',
        data: 'Kỳ của KT14',
        expected: 'Tab 1 bị chặn: kỳ đã thanh toán; bỏ đánh dấu bắt buộc lý do, xong kỳ về "Đã đóng"',
    }, async (tc) => {
        const latest = lastPeriod(S2);
        await openPeriod(owner, latest.code);
        await openPeriod(tabTwo, latest.code);
        await click(tabTwo, tabTwo.getByRole('button', { name: 'Đã thanh toán', exact: true }), 'Bấm "Đã thanh toán"');
        await sleep(2000);
        const paidStatus = lastPeriod(S2).status;
        const reopened = await reasonDialog(owner, 'Mở lại kỳ', 'Ví dụ: đóng nhầm, thiếu lượt', 'TC KT15', 'Mở lại kỳ');
        await tc.shot(owner, 'Tab 1 bị chặn: kỳ đã thanh toán');
        await owner.keyboard.press('Escape');
        await tabTwo.reload();
        await click(tabTwo, tabTwo.getByRole('button', { name: 'Bỏ đánh dấu thanh toán' }), 'Bấm "Bỏ đánh dấu thanh toán"');
        await tabTwo.locator('dialog[open]').waitFor();
        await tc.shot(tabTwo, 'Bỏ đánh dấu thanh toán: bắt buộc nhập lý do');
        await tabTwo.keyboard.press('Escape');
        const unmarked = await reasonDialog(tabTwo, 'Bỏ đánh dấu thanh toán', 'Ví dụ: bấm nhầm', 'TC KT15 bấm nhầm',
            'Bỏ đánh dấu');
        const finalStatus = lastPeriod(S2).status;
        tc.check(paidStatus === 'paid', 'Tab 2 đánh dấu được');
        tc.check(!reopened.ok && reopened.text.includes('thanh toán'), 'Tab 1 bị chặn vì đã thanh toán');
        tc.check(unmarked.ok && finalStatus === 'closed', 'Bỏ đánh dấu xong về "Đã đóng"');
        tc.actual(`Sau tab 2: ${paidStatus}; tab 1: ${reopened.text}; sau bỏ đánh dấu: ${finalStatus}`);
    });

    await testCase({
        id: 'KT16', flow: FLOW, screen: 'Kết toán (Seller)', title: 'Seller xem lịch sử kỳ của mình',
        steps: 'Seller 02 mở trang kết toán của mình và một kỳ',
        data: 'fakeseller02',
        expected: 'Thấy lịch sử kỳ (cả kỳ đã hủy do mở lại); trang kỳ chỉ xem, không có Mở lại / Đã thanh toán / Điều chỉnh',
    }, async (tc) => {
        await openSellerSettlement(seller, S2);
        await tc.shot(seller, 'Seller 02: lịch sử kỳ của mình', { fullPage: true });
        await openPeriod(seller, lastPeriod(S2).code);
        const buttons = await seller.getByRole('button', { name: /Mở lại kỳ|Đã thanh toán|Điều chỉnh/ }).count();
        await tc.shot(seller, 'Seller 02 xem một kỳ: chỉ xem');
        tc.check(buttons === 0, 'Không có nút sửa');
        tc.actual(`Số nút Mở lại/Đã thanh toán/Điều chỉnh: ${buttons}`);
    });
    await tabTwo.close();

    // ------------------------------------------------------------------ quá 5000 lượt
    await testCase({
        id: 'KT17', flow: FLOW, screen: 'Kết toán (chi tiết)', title: 'Sự cố: người bán có hơn 5000 lượt chưa kết toán',
        steps: 'Giả lập trong DB: Seller 03 có 5003 lượt cũ 30 ngày (khách đã hết hạn và bị gỡ); Owner đóng kỳ',
        data: 'fakeseller03; DB: 5003 khách + 5003 lượt, thời điểm bán cách nhau 1 giờ',
        expected: 'Trang ghi rõ có nhiều lượt hơn mức hiển thị; kỳ chốt 5000 lượt cũ nhất (150.000 ngày); '
            + '3 lượt mới nhất còn lại cho kỳ sau',
    }, async (tc) => {
        const S3 = SELLER.fakeseller03;
        const capRows = Number(one(`SELECT count(*) FROM sales WHERE email_at_sale LIKE 'cap%-${RUN}@example.test'`));
        if (capRows === 0) {
            sql(`
                WITH m AS (
                    INSERT INTO members (team_id, email, owner_user_id, sale_status, invited_at, expires_at,
                                         removed_at, removed_reason, seat_state)
                    SELECT 1, 'cap' || g || '-${RUN}@example.test', ${S3}, 'removed',
                           now() - (6000 - g) * interval '1 hour',
                           now() - (6000 - g) * interval '1 hour' + interval '30 days',
                           now() - interval '1 day', 'expired', 'absent'
                    FROM generate_series(1, 5003) g
                    RETURNING id, email, invited_at
                )
                INSERT INTO sales (kind, seller_id, team_id, member_id, email_at_sale, days, idempotency_key, created_at)
                SELECT 'new_invite', ${S3}, 1, id, email, 30, 'tc-cap-' || email, invited_at FROM m
            `);
        }
        const before = unsettled(S3);
        await openSellerSettlement(owner, S3);
        const note = (await mainText(owner)).includes('nhiều lượt hơn mức hiển thị');
        await tc.shot(owner, 'Trang chi tiết Seller 03: báo có nhiều lượt hơn mức hiển thị');
        await openSellerSettlement(owner, S3, { closeDialog: true });
        await tc.shot(owner, 'Hộp xác nhận: chốt 5000 lượt cũ nhất');
        const result = await confirmClose(owner);
        await sleep(1500);
        await tc.shot(owner, 'Sau khi đóng: còn 3 lượt mới nhất chờ kỳ sau');
        const period = lastPeriod(S3);
        const left = unsettled(S3);
        const leftEmails = sql(`SELECT s.email_at_sale FROM sales s WHERE s.seller_id = ${S3}
            AND NOT EXISTS (SELECT 1 FROM settlement_period_items i WHERE i.sale_id = s.id) ORDER BY s.created_at`)
            .map((row) => row[0]);
        tc.check(note, 'Trang báo có nhiều lượt hơn mức hiển thị');
        tc.check(result.closed && period.sales === 5000 && period.days === 150000, 'Kỳ 5000 lượt, 150.000 ngày');
        tc.check(left.count === before.count - 5000, 'Phần còn lại chờ kỳ sau');
        const newestClosed = one(`SELECT max(s.created_at) FROM sales s JOIN settlement_period_items i ON i.sale_id = s.id
            JOIN settlement_periods p ON p.id = i.period_id WHERE p.code = '${period.code}'`);
        const oldestLeft = one(`SELECT min(s.created_at) FROM sales s WHERE s.seller_id = ${S3}
            AND NOT EXISTS (SELECT 1 FROM settlement_period_items i WHERE i.sale_id = s.id)`);
        tc.check(oldestLeft === null || newestClosed < oldestLeft, 'Kỳ lấy lượt cũ nhất, phần còn lại là lượt mới nhất');
        tc.actual(`Trước: ${before.count} lượt; kỳ ${period.code}: ${period.sales} lượt, ${period.days} ngày; `
            + `còn ${left.count} lượt (${leftEmails.slice(-6).join(', ')}); đóng mất ${result.seconds} giây`);
    });
}
