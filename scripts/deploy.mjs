// Deploy MilestoneJudge to GenLayer Studionet.
// Usage: PRIVATE_KEY=0x... node scripts/deploy.mjs
// Never commit a real key. Studionet GEN is testnet-only.
import fs from "node:fs";
import { createAccount, createClient } from "genlayer-js";
import { studionet } from "genlayer-js/chains";

const key = process.env.PRIVATE_KEY;
if (!key) throw new Error("Set PRIVATE_KEY (testnet wallet only)");

const account = createAccount(key);
const client = createClient({ chain: studionet, account });
const code = fs.readFileSync(
  new URL("../contracts/milestone_judge.py", import.meta.url),
  "utf8",
);

const quote = await client.estimateTransactionFees({
  leaderTimeunitsAllocation: 100n,
  validatorTimeunitsAllocation: 200n,
  appealRounds: 0n,
  rotations: [5n],
});
if (quote.feeValue > 250000000000000000n) {
  throw new Error("fee quote exceeds 0.25 GEN cap");
}

const hash = await client.deployContract({
  code,
  args: [
    "Ship a public GenLayer demo",
    "Public GitHub repo with README, a working Intelligent Contract, " +
      "tests, and a short demo or usage guide",
    70,
  ],
  leaderOnly: false,
  consensusMaxRotations: 5,
  fees: { distribution: quote.distribution, feeValue: quote.feeValue },
});
console.log("deploy tx:", hash);
const receipt = await client.waitForTransactionReceipt({
  hash,
  waitUntil: "decided",
  interval: 5000,
  retries: 60,
});
console.log(JSON.stringify(receipt, null, 2));
