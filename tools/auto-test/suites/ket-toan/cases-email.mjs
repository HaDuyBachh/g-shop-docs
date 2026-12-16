// Luồng Đổi email (DE).
import { testCase, salesOf, addFault, sql, fake, TEAM1 } from '../../core/lib.mjs';
import {
    mail, SELLER, sleep, invite, changeEmail, waitBanner, openMenu, dialogText, sell, unsettled,
    openSellerSettlement, memberOf, failInsert, dropFailure,
} from './steps.mjs';

const FLOW = 'Đổi email';
const SCREEN = 'Khách hàng';

function chatGptState(email) {
    const account = fake('GET', `/__fake/accounts/${TEAM1}`).json;
    if (account.userList.some((user) => user.email === email)) {
        return 'đang ở Team';
    }
    if (account.inviteList.some((item) => (item.email_address ?? item.email) === email)) {
        return 'có lời mời';
    }
    return 'không có';
}

export async function emailCases({ seller, owner }) {
    const de01 = mail('de01');
    const de01b = mail('de01b');
    const de01c = mail('de01c');
    await testCase({
        id: 'DE01', flow: FLOW, screen: `${SCREEN}, Kết toán`, title: 'Đổi email bình thường: không tính thêm lượt',
        steps: 'Seller 02 mời khách 30 ngày; đổi email sang email mới; Owner xem Kết toán Seller 02',
        data: `${de01} → ${de01b}`,
        expected: 'Đổi xong: email cũ bị gỡ, email mới được mời, hạn giữ nguyên; không tạo lượt mới; Kết toán vẫn 1 lượt '
            + '30 ngày ghi email lúc ADD, kèm dòng "Đã đổi email, nay là …"',
    }, async (tc) => {
        await invite(seller, [de01]);
        const before = memberOf(de01);
        const unsettledBefore = unsettled(SELLER.fakeseller02);
        await changeEmail(seller, de01, de01b, {
            shot: (page) => tc.shot(page, 'Hộp thoại Đổi email: đã đổi 0/2 lần, hạn và người quản lý giữ nguyên'),
        });
        const line = await waitBanner(seller, de01);
        await tc.shot(seller, 'Kết quả: đã đổi sang email mới, hạn giữ nguyên');
        const after = memberOf(de01b);
        const unsettledAfter = unsettled(SELLER.fakeseller02);
        await openSellerSettlement(owner, SELLER.fakeseller02);
        const row = owner.locator('tr', { hasText: de01 }).first();
        await row.scrollIntoViewIfNeeded();
        const rowText = await row.innerText();
        await tc.shot(owner, 'Kết toán: lượt vẫn ghi email lúc ADD, thêm dòng "Đã đổi email, nay là …"');
        tc.check(line.includes('Đã đổi sang'), 'Kết quả "Đã đổi sang"');
        tc.check(after && after.expiresAt === before.expiresAt, 'Hạn của email mới = hạn cũ');
        tc.check(after && after.previousId === before.id, 'Email mới nối với khách cũ');
        tc.check(salesOf(de01b).length === 0 && salesOf(de01).length === 1, 'Không tạo lượt mới');
        tc.check(unsettledAfter.count === unsettledBefore.count && unsettledAfter.days === unsettledBefore.days,
            'Số chưa kết toán không đổi');
        tc.check(rowText.includes(`nay là: ${de01b}`), 'Kết toán hiện email mới trên cùng lượt');
        tc.actual(`${line}; hạn ${before.expiresAt} → ${after?.expiresAt}; lượt email mới: ${salesOf(de01b).length}; `
            + `chưa kết toán ${unsettledBefore.count}/${unsettledBefore.days} → ${unsettledAfter.count}/${unsettledAfter.days}`);
    });

    await testCase({
        id: 'DE02', flow: FLOW, screen: SCREEN, title: 'Đổi email quá số lần trong chu kỳ (giới hạn 2)',
        steps: 'Đổi tiếp lần 2 (được); mở Đổi email lần 3',
        data: `${de01b} → ${de01c} → (lần 3)`,
        expected: 'Lần 2 đổi được. Lần 3: Seller phải "Gửi yêu cầu" cho Owner duyệt; không tạo lượt',
    }, async (tc) => {
        await changeEmail(seller, de01b, de01c);
        const second = await waitBanner(seller, de01b);
        await openMenu(seller, de01c, 'Đổi email');
        const text = await dialogText(seller);
        await tc.shot(seller, 'Lần 3: đã hết 2 lần, chỉ gửi yêu cầu cho Owner');
        await seller.keyboard.press('Escape');
        tc.check(second.includes('Đã đổi sang'), 'Lần 2 đổi được');
        tc.check(text.includes('Gửi yêu cầu'), 'Lần 3 phải gửi yêu cầu');
        tc.check(salesOf(de01c).length === 0, 'Không tạo lượt');
        tc.actual(`Lần 2: ${second}; lần 3: ${text.includes('Gửi yêu cầu') ? 'nút "Gửi yêu cầu"' : text.slice(0, 200)}`);
    });

    const de03 = mail('de03');
    const de03b = mail('de03b');
    await testCase({
        id: 'DE03', flow: FLOW, screen: SCREEN, title: 'Sự cố: mời email mới bị ChatGPT trả lời chậm nhưng đã gửi',
        steps: 'Hẹn lệnh mời email mới chờ 20 giây (vẫn tạo lời mời); Seller đổi email',
        data: `${de03} → ${de03b}; lỗi giả: invites.create chờ 20 giây`,
        expected: 'Hệ thống đọc lại ChatGPT, thấy lời mời → đổi thành công, không tạo lượt',
    }, async (tc) => {
        await invite(seller, [de03]);
        addFault({ op: 'invites.create', email: de03b, delayMs: 20000, applyChange: true, times: 1 });
        await changeEmail(seller, de03, de03b);
        const line = await waitBanner(seller, de03, 150000);
        await tc.shot(seller, 'Kết quả sau khi ChatGPT trả lời chậm');
        tc.check(line.includes('Đã đổi sang'), 'Đổi thành công');
        tc.check(salesOf(de03b).length === 0 && salesOf(de03).length === 1, 'Không tạo lượt mới');
        tc.actual(`${line}; lượt email mới: ${salesOf(de03b).length}`);
    });

    const de04 = mail('de04');
    const de04b = mail('de04b');
    await testCase({
        id: 'DE04', flow: FLOW, screen: SCREEN, title: 'Sự cố: ChatGPT từ chối email mới',
        steps: 'Hẹn lệnh mời email mới bị từ chối (AccessDeny); Seller đổi email',
        data: `${de04} → ${de04b}; lỗi giả: invite_access_deny`,
        expected: 'Không đổi: email cũ vẫn đang dùng, không gỡ gì; không tạo lượt',
    }, async (tc) => {
        await invite(seller, [de04]);
        addFault({ op: 'invites.create', email: de04b, preset: 'invite_access_deny', times: 1 });
        await changeEmail(seller, de04, de04b);
        const line = await waitBanner(seller, de04);
        await tc.shot(seller, 'Kết quả: chưa đổi, email cũ giữ nguyên');
        const old = memberOf(de04);
        tc.check(!line.includes('Đã đổi sang'), 'Không báo đổi thành công');
        tc.check(old.saleStatus === 'invited' && memberOf(de04b) === null, 'Email cũ vẫn đang bán, không có email mới');
        tc.check(chatGptState(de04) !== 'không có', 'Email cũ vẫn còn trên ChatGPT');
        tc.check(salesOf(de04b).length === 0, 'Không tạo lượt');
        tc.actual(`${line}; email cũ: ${old.saleStatus}, ChatGPT ${chatGptState(de04)}; email mới trong DB: `
            + `${memberOf(de04b) ? 'có' : 'không'}`);
    });

    const de05 = mail('de05');
    const de05b = mail('de05b');
    await testCase({
        id: 'DE05', flow: FLOW, screen: SCREEN, title: 'Sự cố: mời email mới được nhưng gỡ email cũ lỗi',
        steps: 'Hẹn mọi lệnh gỡ email cũ trả lỗi 500 (không gỡ); Seller đổi email',
        data: `${de05} → ${de05b}; lỗi giả: users.delete / invites.delete 500`,
        expected: 'Vẫn đổi: email mới được mời, hạn giữ nguyên; email cũ ghi "Gỡ chưa xong" để dọn tự động gỡ sau; '
            + 'không tạo lượt',
    }, async (tc) => {
        await invite(seller, [de05]);
        addFault({ op: 'users.delete', email: de05, preset: 'internal_error', applyChange: false, times: 0 });
        addFault({ op: 'invites.delete', email: de05, preset: 'internal_error', applyChange: false, times: 0 });
        await changeEmail(seller, de05, de05b);
        const line = await waitBanner(seller, de05, 180000);
        await tc.shot(seller, 'Kết quả: đã đổi, email cũ chưa gỡ được');
        const old = sql(`SELECT sale_status, seat_state FROM members WHERE email = '${de05}' ORDER BY id DESC LIMIT 1`)[0];
        tc.check(line.includes('Đã đổi sang'), 'Đổi thành công');
        tc.check(memberOf(de05b)?.saleStatus === 'invited', 'Email mới đang bán');
        tc.check(old[0] === 'removed' && old[1] !== 'absent', 'Email cũ "Gỡ chưa xong" (đã gỡ trong hệ thống, còn trên ChatGPT)');
        tc.check(chatGptState(de05) !== 'không có', 'Email cũ vẫn còn trên ChatGPT');
        tc.check(salesOf(de05b).length === 0, 'Không tạo lượt');
        tc.actual(`${line}; email cũ: ${old.join('/')}, ChatGPT ${chatGptState(de05)}`);
    });

    const de06 = mail('de06');
    const de06b = mail('de06b');
    await testCase({
        id: 'DE06', flow: FLOW, screen: SCREEN, title: 'Sự cố: ChatGPT đã mời email mới nhưng DB lỗi khi lưu',
        steps: 'Gắn trigger làm lệnh ghi khách mới (email mới) lỗi; Seller đổi email',
        data: `${de06} → ${de06b}; DB giả lỗi: trigger BEFORE INSERT ON members`,
        expected: 'Báo chưa lưu được, báo Owner; email cũ vẫn đang bán trong hệ thống; không tạo lượt',
    }, async (tc) => {
        await invite(seller, [de06]);
        failInsert('members', `NEW.email = '${de06b}'`);
        let line;
        try {
            await changeEmail(seller, de06, de06b);
            line = await waitBanner(seller, de06);
        } finally {
            dropFailure('members');
        }
        await tc.shot(seller, 'Kết quả: ChatGPT đã mời email mới nhưng chưa lưu được');
        const old = memberOf(de06);
        tc.check(line.includes('chưa lưu được'), 'Báo "chưa lưu được"');
        tc.check(old.saleStatus === 'invited' && memberOf(de06b) === null, 'Email cũ vẫn đang bán, chưa có email mới');
        tc.check(salesOf(de06b).length === 0 && salesOf(de06).length === 1, 'Không tạo lượt');
        tc.actual(`${line}; email cũ ${old.saleStatus}; email mới trên ChatGPT: ${chatGptState(de06b)}`);
    });

    await testCase({
        id: 'DE07', flow: FLOW, screen: `${SCREEN}, Kết toán`, title: 'Đổi email rồi gia hạn email mới',
        steps: 'Seller gia hạn 30 ngày email mới của DE03',
        data: de03b,
        expected: 'Lượt Gia hạn mới ghi email mới; lượt Mời mới cũ vẫn ghi email cũ; mỗi lượt đúng số ngày đã bán',
    }, async (tc) => {
        const line = await sell(seller, de03b, 'renew');
        await openSellerSettlement(owner, SELLER.fakeseller02);
        const row = owner.locator('tr', { hasText: de03b }).first();
        await row.scrollIntoViewIfNeeded();
        await tc.shot(owner, 'Kết toán: lượt Mời mới (email cũ) và lượt Gia hạn (email mới)');
        tc.check(salesOf(de03).length === 1 && salesOf(de03).every((s) => s[1] === 'new_invite'), 'Lượt cũ ghi email cũ');
        tc.check(salesOf(de03b).length === 1 && salesOf(de03b)[0][1] === 'renew', 'Lượt Gia hạn ghi email mới');
        tc.actual(`${line}; email cũ: ${salesOf(de03).map((s) => s[1])}; email mới: ${salesOf(de03b).map((s) => s[1])}`);
    });

    return { de01c, de03b, de05b };
}
