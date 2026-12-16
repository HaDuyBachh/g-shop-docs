import { openBrowser, closeBrowser, login, clearFaults } from '../../core/lib.mjs';
import { inviteCases } from './cases-invite.mjs';
import { emailCases } from './cases-email.mjs';
import { settleCases } from './cases-settle.mjs';
import { mail } from './steps.mjs';

clearFaults();
await openBrowser();
const seller = await login('fakeseller02');
const owner = await login('owner');
try {
    const invited = await inviteCases({ seller, owner });
    await emailCases({ seller, owner });
    await settleCases({ seller, owner, names: invited });
} finally {
    clearFaults();
    await closeBrowser();
}
