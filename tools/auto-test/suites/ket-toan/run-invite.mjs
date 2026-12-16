import { openBrowser, closeBrowser, login, clearFaults } from '../../core/lib.mjs';
import { inviteCases } from './cases-invite.mjs';

clearFaults();
await openBrowser();
const seller = await login('fakeseller02');
const owner = await login('owner');
try {
    await inviteCases({ seller, owner });
} finally {
    clearFaults();
    await closeBrowser();
}
