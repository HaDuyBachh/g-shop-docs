// Luồng Mời khách (MK) and Gia hạn / Mua lại (GH).
import { testCase, salesOf, addFault, clearFaults, acceptInvite, fake, sql, one, TEAM1, click, markStep } from '../../core/lib.mjs';
import {
    mail, SELLER, sleep, fillInvite, clickInvite, waitInviteResult, invite, openMenu, confirmDialog,
    waitBanner, sell, unsettled, openSellerSettlement, memberOf, failInsert, dropFailure,
} from './steps.mjs';

function fakeHas(email) {
    const account = fake('GET', `/__fake/accounts/${TEAM1}`).json;
    const isUser = account.userList.some((user) => user.email === email);
    const isInvite = account.inviteList.some((item) => (item.email_address ?? item.email) === email);
    return { isUser, isInvite };
}

export async function inviteCases({ seller, owner }) {
    const SCREEN = 'Mời khách';
    const FLOW = 'Mời khách';

    const mk01 = mail('mk01');
    await testCase({
        id: 'MK01', flow: FLOW, screen: SCREEN, title: 'Mời mới gói 30 ngày, ChatGPT trả lời bình thường',
        steps: 'Seller 02 nhập 1 email, chọn FAKE Team 01, gói 30 ngày, bấm Mời',
        data: mk01,
        expected: '"Đã mời"; tạo đúng 1 lượt Mời mới 30 ngày; Kết toán của Seller 02 tăng 1 lượt, 30 ngày',
    }, async (tc) => {
        const before = unsettled(SELLER.fakeseller02);
        await fillInvite(seller, [mk01]);
        await tc.shot(seller, 'Nhập email, chọn Team và gói 30 ngày');
        await clickInvite(seller);
        const result = await waitInviteResult(seller);
        await tc.shot(seller, 'Kết quả mời: "Đã mời", có hạn dùng 30 ngày');
        const sales = salesOf(mk01);
        const after = unsettled(SELLER.fakeseller02);
        tc.check(result.includes('Đã mời'), 'Kết quả "Đã mời"');
        tc.check(sales.length === 1 && sales[0][1] === 'new_invite' && sales[0][2] === '30', '1 lượt Mời mới 30 ngày');
        tc.check(after.count === before.count + 1 && after.days === before.days + 30, 'Chưa kết toán +1 lượt, +30 ngày');
        await openSellerSettlement(owner, SELLER.fakeseller02);
        await tc.shot(owner, `Owner xem Kết toán Seller 02: có lượt #${sales[0]?.[0]} "Chưa kết toán"`);
        tc.actual(`Đã mời; ${sales.length} lượt (${sales.map((s) => `${s[1]} ${s[2]} ngày`).join(', ')}); `
            + `chưa kết toán ${before.count}→${after.count} lượt, ${before.days}→${after.days} ngày`);
    });

    const mk02 = mail('mk02');
    await testCase({
        id: 'MK02', flow: FLOW, screen: SCREEN, title: 'Tự nhập trên 365 ngày phải tích xác nhận',
        steps: 'Chọn "Tự nhập" 400 ngày; thử bấm Mời khi chưa tích; tích "đã kiểm tra lại" rồi bấm Mời',
        data: `${mk02}, 400 ngày`,
        expected: 'Chưa tích: nút Mời bị khóa. Tích xong: "Đã mời", 1 lượt 400 ngày',
    }, async (tc) => {
        await fillInvite(seller, [mk02], { plan: 400 });
        const inviteButton = seller.getByRole('button', { name: 'Mời', exact: true });
        const lockedBefore = await inviteButton.isDisabled();
        await tc.shot(seller, 'Nhập 400 ngày: hiện ô tích xác nhận, nút Mời bị khóa');
        markStep(seller, seller.locator('form input[type="checkbox"]').locator('..'), 'Tích "Tôi đã kiểm tra lại"');
        await seller.locator('form input[type="checkbox"]').check();
        const lockedAfter = await inviteButton.isDisabled();
        await tc.shot(seller, 'Đã tích "đã kiểm tra lại": nút Mời bấm được');
        await clickInvite(seller);
        const result = await waitInviteResult(seller);
        await tc.shot(seller, 'Kết quả: "Đã mời" 400 ngày');
        const sales = salesOf(mk02);
        tc.check(lockedBefore, 'Nút Mời khóa khi chưa tích');
        tc.check(!lockedAfter, 'Nút Mời mở khi đã tích');
        tc.check(result.includes('Đã mời'), 'Kết quả "Đã mời"');
        tc.check(sales.length === 1 && sales[0][2] === '400', '1 lượt 400 ngày');
        tc.actual(`Nút khóa trước khi tích: ${lockedBefore}; sau khi tích: ${!lockedAfter ? 'mở' : 'vẫn khóa'}; `
            + `${sales.length} lượt ${sales[0]?.[2]} ngày`);
    });

    const mk03 = mail('mk03');
    await testCase({
        id: 'MK03', flow: FLOW, screen: SCREEN, title: 'Tự nhập quá 3650 ngày',
        steps: 'Chọn "Tự nhập" 4000 ngày',
        data: `${mk03}, 4000 ngày`,
        expected: 'Hiện "Tối đa 3650 ngày cho một lần mời", nút Mời bị khóa, không tạo lượt',
    }, async (tc) => {
        await fillInvite(seller, [mk03], { plan: 4000 });
        const text = await seller.locator('form').innerText();
        const locked = await seller.getByRole('button', { name: 'Mời', exact: true }).isDisabled();
        await tc.shot(seller, 'Báo "Tối đa 3650 ngày", nút Mời bị khóa');
        tc.check(text.includes('Tối đa 3650 ngày'), 'Có dòng báo tối đa 3650 ngày');
        tc.check(locked, 'Nút Mời khóa');
        tc.check(salesOf(mk03).length === 0, 'Không có lượt');
        tc.actual(`Dòng báo: ${text.includes('Tối đa 3650 ngày') ? 'có' : 'không'}; nút Mời khóa: ${locked}; 0 lượt`);
    });

    await testCase({
        id: 'MK04', flow: FLOW, screen: SCREEN, title: 'Mời lại email đã có trong Team',
        steps: 'Mời lại email của MK01 vào FAKE Team 01',
        data: mk01,
        expected: '"Đã có trong Team", không gửi lên ChatGPT, không thêm lượt',
    }, async (tc) => {
        const result = await invite(seller, [mk01]);
        await tc.shot(seller, 'Kết quả: "Đã có trong Team"');
        const sales = salesOf(mk01);
        tc.check(result.includes('Đã có trong Team'), 'Kết quả "Đã có trong Team"');
        tc.check(sales.length === 1, 'Vẫn chỉ 1 lượt');
        tc.actual(`${result.split('\n').slice(-2).join(' ')}; số lượt của email: ${sales.length}`);
    });

    const removedEmail = one(`select m.email from members m where m.owner_user_id = 3 and m.sale_status = 'removed'
        and not exists (select 1 from members o where o.email = m.email and o.owner_user_id <> 3)
        and m.email not like '%-r_@example.test' order by m.id limit 1`);
    await testCase({
        id: 'MK05', flow: FLOW, screen: SCREEN, title: 'Mời email Seller khác đã gỡ (bị khóa, phải xin chuyển quyền)',
        steps: `Seller 02 mời ${removedEmail} (Seller 01 đã gỡ khách này) vào FAKE Team 02`,
        data: removedEmail,
        expected: '"Có người quản lý" kèm nút xin chuyển quyền, không tạo lượt cho Seller 02',
    }, async (tc) => {
        const before = salesOf(removedEmail).length;
        const result = await invite(seller, [removedEmail], { team: 'FAKE Team 02' });
        await tc.shot(seller, 'Kết quả: "Có người quản lý", phải xin chuyển quyền');
        const after = salesOf(removedEmail).length;
        tc.check(result.includes('Có người quản lý'), 'Kết quả "Có người quản lý"');
        tc.check(after === before, 'Không thêm lượt');
        tc.actual(`${result.includes('Có người quản lý') ? 'Có người quản lý' : result}; lượt ${before}→${after}`);
    });

    const activeEmail = one(`select m.email from members m where m.owner_user_id = 3 and m.sale_status = 'invited'
        and m.expires_at > now() + interval '3 days' and m.team_id = 1
        and not exists (select 1 from members o where o.email = m.email and (o.owner_user_id <> 3 or o.team_id <> 1))
        and m.email not like '%-r_@example.test' order by m.id limit 1`);
    await testCase({
        id: 'MK14', flow: FLOW, screen: SCREEN, title: 'Mời email Seller khác đang dùng, vào Team khác (được mời, đúng thiết kế)',
        steps: `Seller 02 mời ${activeEmail} (khách còn hạn của Seller 01 ở Team 01) vào FAKE Team 02`,
        data: activeEmail,
        expected: '"Đã mời" vào Team 02, 1 lượt mới cho Seller 02; lượt của Seller 01 ở Team 01 giữ nguyên '
            + '(chỉ chặn khi khách của Seller khác đã gỡ hoặc hết hạn)',
    }, async (tc) => {
        const before = salesOf(activeEmail);
        const result = await invite(seller, [activeEmail], { team: 'FAKE Team 02' });
        await tc.shot(seller, 'Kết quả: "Đã mời" vào FAKE Team 02');
        const after = salesOf(activeEmail);
        const sellerTwoNew = after.filter((row) => row[3] === '4').length - before.filter((row) => row[3] === '4').length;
        const sellerOneSame = after.filter((row) => row[3] === '3').length === before.filter((row) => row[3] === '3').length;
        tc.check(result.includes('Đã mời'), 'Kết quả "Đã mời"');
        tc.check(sellerTwoNew === 1, '1 lượt mới cho Seller 02');
        tc.check(sellerOneSame, 'Lượt của Seller 01 giữ nguyên');
        tc.actual(`${result.includes('Đã mời') ? 'Đã mời' : result}; Seller 02 +${sellerTwoNew} lượt; `
            + `lượt Seller 01 ${sellerOneSame ? 'giữ nguyên' : 'bị đổi'}`);
    });

    const mk06 = mail('mk06');
    await testCase({
        id: 'MK06', flow: FLOW, screen: SCREEN, title: 'Sự cố: ChatGPT trả lời chậm quá 15 giây nhưng thực ra đã mời',
        steps: 'Hẹn ChatGPT giả chờ 20 giây mới trả lời lệnh mời (lời mời vẫn được tạo); Seller bấm Mời',
        data: `${mk06}; lỗi giả: invites.create chờ 20 giây, vẫn tạo lời mời`,
        expected: 'Hệ thống hết giờ chờ, tự đọc lại ChatGPT, thấy lời mời → "Đã mời", đúng 1 lượt',
    }, async (tc) => {
        addFault({ op: 'invites.create', email: mk06, delayMs: 20000, applyChange: true, times: 1 });
        await fillInvite(seller, [mk06]);
        await clickInvite(seller);
        await sleep(8000);
        await tc.shot(seller, 'Đang chờ ChatGPT (ChatGPT giả đang treo 20 giây)');
        const result = await waitInviteResult(seller);
        await tc.shot(seller, 'Sau khi đọc lại ChatGPT: "Đã mời"');
        const sales = salesOf(mk06);
        tc.check(result.includes('Đã mời'), 'Kết quả "Đã mời"');
        tc.check(sales.length === 1, 'Đúng 1 lượt');
        tc.actual(`${result.split('\n').slice(-2).join(' ')}; ${sales.length} lượt`);
    });

    const mk07 = mail('mk07');
    await testCase({
        id: 'MK07', flow: FLOW, screen: SCREEN, title: 'Sự cố: ChatGPT chậm và đọc lại cũng lỗi (chưa rõ kết quả), rồi bấm Mời lại',
        steps: 'Hẹn lệnh mời chờ 20 giây (vẫn tạo lời mời) và mọi lệnh đọc danh sách bị rớt mạng; bấm Mời. '
            + 'Gỡ lỗi giả, bấm Mời lại',
        data: `${mk07}; lỗi giả: invites.create chờ 20 giây + users.list/invites.list rớt kết nối`,
        expected: 'Lần 1: "Chưa rõ kết quả", không tính lượt. Lần 2: "Đã mời" (dùng lại lời mời cũ), tổng đúng 1 lượt',
    }, async (tc) => {
        addFault({ op: 'invites.create', email: mk07, delayMs: 20000, applyChange: true, times: 1 });
        addFault({ op: 'invites.list', accountId: TEAM1, drop: true, times: 0 });
        addFault({ op: 'users.list', accountId: TEAM1, drop: true, times: 0 });
        const first = await invite(seller, [mk07]);
        await tc.shot(seller, 'Lần 1: "Chưa rõ kết quả", chưa ghi nhận');
        const salesAfterFirst = salesOf(mk07).length;
        const onChatGpt = fakeHas(mk07);
        clearFaults();
        const second = await invite(seller, [mk07]);
        await tc.shot(seller, 'Lần 2 (Mời lại): "Đã mời"');
        const sales = salesOf(mk07);
        tc.check(first.includes('Chưa rõ kết quả'), 'Lần 1 "Chưa rõ kết quả"');
        tc.check(salesAfterFirst === 0, 'Lần 1 không tính lượt');
        tc.check(onChatGpt.isInvite || onChatGpt.isUser, 'ChatGPT thực ra đã có lời mời');
        tc.check(second.includes('Đã mời'), 'Lần 2 "Đã mời"');
        tc.check(sales.length === 1, 'Tổng đúng 1 lượt');
        tc.actual(`Lần 1: ${first.includes('Chưa rõ kết quả') ? 'Chưa rõ kết quả' : first}, ${salesAfterFirst} lượt `
            + `(ChatGPT có lời mời: ${onChatGpt.isInvite || onChatGpt.isUser}); lần 2: `
            + `${second.includes('Đã mời') ? 'Đã mời' : second}; tổng ${sales.length} lượt`);
    });

    const mk08 = mail('mk08');
    await testCase({
        id: 'MK08', flow: FLOW, screen: SCREEN, title: 'Sự cố: chưa rõ kết quả, khách đã vào Team trước khi Mời lại',
        steps: 'Như MK07; sau lần 1 cho khách bấm nhận lời mời trên ChatGPT giả; bấm Mời lại',
        data: `${mk08}; lỗi giả như MK07 + khách nhận lời mời`,
        expected: 'Lần 2: ChatGPT báo khách đã là thành viên; vì lần trước hệ thống mời chưa rõ kết quả nên ghi nhận '
            + '("Đã mời", lần trước chưa rõ kết quả, nay khách đã ở trong Team), đúng 1 lượt',
    }, async (tc) => {
        addFault({ op: 'invites.create', email: mk08, delayMs: 20000, applyChange: true, times: 1 });
        addFault({ op: 'invites.list', accountId: TEAM1, drop: true, times: 0 });
        addFault({ op: 'users.list', accountId: TEAM1, drop: true, times: 0 });
        const first = await invite(seller, [mk08]);
        clearFaults();
        acceptInvite(TEAM1, mk08);
        const joined = fakeHas(mk08).isUser;
        const second = await invite(seller, [mk08]);
        await tc.shot(seller, 'Mời lại: "Đã mời", ghi nhận khách đã ở trong Team');
        const sales = salesOf(mk08);
        const member = memberOf(mk08);
        tc.check(first.includes('Chưa rõ kết quả'), 'Lần 1 "Chưa rõ kết quả"');
        tc.check(joined, 'Khách đã vào Team trên ChatGPT');
        tc.check(/chưa rõ kết quả, nay khách đã ở trong Team/.test(second), 'Lần 2 ghi nhận khách đã ở trong Team');
        tc.check(sales.length === 1, 'Đúng 1 lượt');
        tc.actual(`Lần 1: ${first.includes('Chưa rõ kết quả') ? 'Chưa rõ kết quả' : first}; khách vào Team: ${joined}; `
            + `lần 2: ${second.split('\n').slice(-1)[0]}; ${sales.length} lượt; trạng thái chỗ: ${member?.seatState}`);
    });

    const mk09 = mail('mk09');
    await testCase({
        id: 'MK09', flow: FLOW, screen: SCREEN, title: 'Sự cố: ChatGPT lỗi 500 và thực sự chưa mời',
        steps: 'Hẹn lệnh mời trả lỗi 500 (không tạo lời mời); bấm Mời; gỡ lỗi, bấm Mời lại',
        data: `${mk09}; lỗi giả: invites.create 500 internal_error`,
        expected: 'Lần 1: đọc lại ChatGPT không thấy lời mời → "Chưa mời được", không tính lượt. Lần 2: "Đã mời", 1 lượt',
    }, async (tc) => {
        addFault({ op: 'invites.create', email: mk09, preset: 'internal_error', applyChange: false, times: 1 });
        const first = await invite(seller, [mk09]);
        await tc.shot(seller, 'Lần 1: "Chưa mời được", ChatGPT không có lời mời');
        const salesAfterFirst = salesOf(mk09).length;
        clearFaults();
        const second = await invite(seller, [mk09]);
        await tc.shot(seller, 'Lần 2: "Đã mời"');
        const sales = salesOf(mk09);
        tc.check(first.includes('Chưa mời được'), 'Lần 1 "Chưa mời được"');
        tc.check(salesAfterFirst === 0, 'Lần 1 không tính lượt');
        tc.check(second.includes('Đã mời') && sales.length === 1, 'Lần 2 "Đã mời", 1 lượt');
        tc.actual(`Lần 1: ${first.split('\n').slice(-2).join(' ')}, ${salesAfterFirst} lượt; lần 2: `
            + `${second.includes('Đã mời') ? 'Đã mời' : second}; tổng ${sales.length} lượt`);
    });

    const mk10 = mail('mk10');
    await testCase({
        id: 'MK10', flow: FLOW, screen: SCREEN, title: 'Sự cố: ChatGPT báo lỗi 500 nhưng thực ra đã mời',
        steps: 'Hẹn lệnh mời trả lỗi 500 nhưng vẫn tạo lời mời; bấm Mời',
        data: `${mk10}; lỗi giả: invites.create 500, vẫn tạo lời mời`,
        expected: 'Hệ thống đọc lại ChatGPT, thấy lời mời → "Đã mời", đúng 1 lượt',
    }, async (tc) => {
        addFault({ op: 'invites.create', email: mk10, preset: 'internal_error', applyChange: true, times: 1 });
        const result = await invite(seller, [mk10]);
        await tc.shot(seller, 'Kết quả: "Đã mời" sau khi đọc lại ChatGPT');
        const sales = salesOf(mk10);
        tc.check(result.includes('Đã mời'), 'Kết quả "Đã mời"');
        tc.check(sales.length === 1, 'Đúng 1 lượt');
        tc.actual(`${result.includes('Đã mời') ? 'Đã mời' : result}; ${sales.length} lượt`);
    });

    const mk11 = mail('mk11');
    await testCase({
        id: 'MK11', flow: FLOW, screen: SCREEN, title: 'Sự cố: ChatGPT từ chối email (AccessDeny)',
        steps: 'Hẹn lệnh mời trả 200 nhưng email nằm trong errored_emails (mẫu thật từ log cũ); bấm Mời',
        data: `${mk11}; lỗi giả: invite_access_deny`,
        expected: '"ChatGPT từ chối" kèm lý do, không tạo khách, không tính lượt',
    }, async (tc) => {
        addFault({ op: 'invites.create', email: mk11, preset: 'invite_access_deny', times: 1 });
        const result = await invite(seller, [mk11]);
        await tc.shot(seller, 'Kết quả: "ChatGPT từ chối"');
        const sales = salesOf(mk11);
        tc.check(result.includes('ChatGPT từ chối'), 'Kết quả "ChatGPT từ chối"');
        tc.check(sales.length === 0 && memberOf(mk11) === null, 'Không có khách, không có lượt');
        tc.actual(`${result.split('\n').slice(-2).join(' ')}; ${sales.length} lượt`);
    });

    const mk12 = mail('mk12');
    await testCase({
        id: 'MK12', flow: FLOW, screen: SCREEN, title: 'Sự cố: ChatGPT đã mời nhưng DB lỗi khi lưu, rồi bấm Mời lại',
        steps: 'Gắn trigger làm lệnh ghi lượt bán của email này lỗi; bấm Mời; gỡ trigger, bấm Mời lại',
        data: `${mk12}; DB giả lỗi: trigger BEFORE INSERT ON sales`,
        expected: 'Lần 1: "Chưa lưu được" (đã mời trên ChatGPT), không có khách, không có lượt (giao dịch rollback). '
            + 'Lần 2: "Đã mời", đúng 1 lượt',
    }, async (tc) => {
        failInsert('sales', `NEW.email_at_sale = '${mk12}'`);
        let first;
        try {
            first = await invite(seller, [mk12]);
        } finally {
            dropFailure('sales');
        }
        await tc.shot(seller, 'Lần 1: "Chưa lưu được", hệ thống báo Owner');
        const memberAfterFirst = memberOf(mk12);
        const salesAfterFirst = salesOf(mk12).length;
        const second = await invite(seller, [mk12]);
        await tc.shot(seller, 'Lần 2: "Đã mời"');
        const sales = salesOf(mk12);
        tc.check(first.includes('Chưa lưu được'), 'Lần 1 "Chưa lưu được"');
        tc.check(memberAfterFirst === null && salesAfterFirst === 0, 'Lần 1: không có khách, không có lượt');
        tc.check(second.includes('Đã mời') && sales.length === 1, 'Lần 2 "Đã mời", 1 lượt');
        tc.actual(`Lần 1: ${first.split('\n').slice(-2).join(' ')}; khách: ${memberAfterFirst ? 'có' : 'không'}, `
            + `${salesAfterFirst} lượt; lần 2: ${second.includes('Đã mời') ? 'Đã mời' : second}; tổng ${sales.length} lượt`);
    });

    const mk13 = mail('mk13');
    await testCase({
        id: 'MK13', flow: FLOW, screen: SCREEN, title: 'Hai tab cùng bấm Mời một email cùng lúc',
        steps: 'Seller 02 mở 2 tab, nhập cùng email, bấm Mời gần như cùng lúc',
        data: mk13,
        expected: 'Một tab "Đã mời", tab kia "Đã có trong Team"; đúng 1 lượt',
    }, async (tc) => {
        const second = await seller.context().newPage();
        await fillInvite(seller, [mk13]);
        await fillInvite(second, [mk13]);
        await Promise.all([clickInvite(seller), clickInvite(second)]);
        const [resultA, resultB] = await Promise.all([waitInviteResult(seller), waitInviteResult(second)]);
        await tc.shot(seller, 'Tab 1');
        await tc.shot(second, 'Tab 2');
        await second.close();
        const sales = salesOf(mk13);
        const texts = [resultA, resultB].map((text) => text.split('\n').slice(-2).join(' '));
        tc.check(sales.length === 1, 'Đúng 1 lượt');
        tc.check(texts.filter((text) => text.includes('Đã mời')).length === 1, 'Chỉ 1 tab "Đã mời"');
        tc.actual(`Tab 1: ${texts[0]}; tab 2: ${texts[1]}; ${sales.length} lượt`);
    });

    // ------------------------------------------------------------------ Gia hạn / Mua lại

    const SALE_FLOW = 'Gia hạn / Mua lại';
    await testCase({
        id: 'GH01', flow: SALE_FLOW, screen: 'Khách hàng', title: 'Seller gia hạn khách đang dùng',
        steps: 'Seller 02 mở Khách hàng, chọn Gia hạn 30 ngày cho khách MK01',
        data: mk01,
        expected: 'Chỉ cộng hạn (không gửi lên ChatGPT), hạn mới = hạn cũ + 30 ngày, thêm 1 lượt Gia hạn 30 ngày',
    }, async (tc) => {
        const before = memberOf(mk01);
        const line = await sell(seller, mk01, 'renew', {
            shot: (page) => tc.shot(page, 'Hộp thoại Gia hạn: hạn mới = hạn cũ + 30 ngày, tính 1 lượt'),
        });
        await tc.shot(seller, 'Kết quả: "Đã gia hạn … Tính 1 lượt"');
        const after = memberOf(mk01);
        const sales = salesOf(mk01);
        const addedDays = (Date.parse(after.expiresAt) - Date.parse(before.expiresAt)) / 86400000;
        tc.check(line.includes('Đã gia hạn'), 'Kết quả "Đã gia hạn"');
        tc.check(Math.round(addedDays) === 30, 'Hạn cộng đúng 30 ngày');
        tc.check(sales.length === 2 && sales[1][1] === 'renew' && sales[1][2] === '30', 'Thêm 1 lượt Gia hạn 30 ngày');
        tc.actual(`${line}; hạn cộng ${addedDays.toFixed(2)} ngày; lượt: ${sales.map((s) => s[1]).join(', ')}`);
    });

    await testCase({
        id: 'GH02', flow: SALE_FLOW, screen: 'Khách hàng', title: 'Khách hết hạn rồi Mua lại',
        steps: 'Giả lập khách MK02 đã hết hạn (lùi hạn trong DB về 2 giờ trước, như thời gian đã trôi); Seller chọn Mua lại 30 ngày',
        data: `${mk02}; DB: members.expires_at = now() - 2 giờ`,
        expected: 'Menu có "Mua lại" thay cho "Gia hạn"; hạn mới = lúc bấm + 30 ngày; thêm 1 lượt Mua lại',
    }, async (tc) => {
        sql(`UPDATE members SET expires_at = now() - interval '2 hours'
             WHERE email = '${mk02}' AND sale_status = 'invited'`);
        const line = await sell(seller, mk02, 'rebuy', {
            shot: (page) => tc.shot(page, 'Hộp thoại Mua lại (khách đã hết hạn)'),
        });
        await tc.shot(seller, 'Kết quả Mua lại');
        const sales = salesOf(mk02);
        const member = memberOf(mk02);
        const daysLeft = (Date.parse(member.expiresAt) - Date.now()) / 86400000;
        tc.check(line.includes('Đã mua lại'), 'Kết quả "Đã mua lại"');
        tc.check(sales.length === 2 && sales[1][1] === 'rebuy', 'Thêm 1 lượt Mua lại');
        tc.check(daysLeft > 29.9 && daysLeft <= 30, 'Hạn mới ≈ lúc bấm + 30 ngày');
        tc.actual(`${line}; lượt: ${sales.map((s) => `${s[1]} ${s[2]}`).join(', ')}; còn ${daysLeft.toFixed(2)} ngày`);
    });

    await testCase({
        id: 'GH03', flow: SALE_FLOW, screen: 'Khách hàng, Thông báo', title: 'Owner gia hạn khách của Seller',
        steps: 'Owner gia hạn 30 ngày khách MK10 (của Seller 02); Seller 02 mở chuông thông báo',
        data: mk10,
        expected: 'Khách chuyển sang Owner; lượt Gia hạn mới tính cho Owner; lượt Mời mới cũ vẫn của Seller 02; '
            + 'Seller 02 nhận thông báo',
    }, async (tc) => {
        const line = await sell(owner, mk10, 'renew', {
            shot: (page) => tc.shot(page, 'Owner mở Gia hạn khách của Seller 02'),
        });
        await tc.shot(owner, 'Kết quả: Owner đã gia hạn');
        const sales = salesOf(mk10);
        const member = memberOf(mk10);
        await seller.reload();
        await click(seller, seller.locator('button[aria-label^="Thông báo"]'), 'Mở chuông thông báo');
        await sleep(1500);
        const notice = await seller.locator('[role="dialog"][aria-label="Thông báo"]').innerText();
        await tc.shot(seller, 'Seller 02 nhận thông báo Owner đã gia hạn và nhận quản lý khách');
        await seller.keyboard.press('Escape');
        tc.check(member.ownerUserId === String(SELLER.owner), 'Khách thuộc Owner');
        tc.check(sales[0]?.[3] === String(SELLER.fakeseller02), 'Lượt cũ vẫn của Seller 02');
        tc.check(sales[1]?.[1] === 'renew' && sales[1]?.[3] === String(SELLER.owner), 'Lượt mới tính cho Owner');
        tc.check(notice.includes(mk10), 'Seller 02 có thông báo về khách này');
        tc.actual(`${line}; người quản lý: ${member.ownerUserId}; lượt: `
            + `${sales.map((s) => `#${s[0]} ${s[1]} người bán ${s[3]}`).join(', ')}; thông báo: ${notice.includes(mk10)}`);
    });

    return { mk01, mk02, mk06, mk09, mk12, mk13 };
}
