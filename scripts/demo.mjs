// Exercise a deployed MilestoneJudge: submit evidence, review it, read back.
// Usage: PRIVATE_KEY=0x... CONTRACT=0x... node scripts/demo.mjs
import { createAccount, createClient } from "genlayer-js";
import { studionet } from "genlayer-js/chains";

const key = process.env.PRIVATE_KEY;
const address = process.env.CONTRACT;
if (!key || !address) throw new Error("Set PRIVATE_KEY and CONTRACT");

const account = createAccount(key);
const client = createClient({ chain: studionet, account });

async function write(functionName, args) {
  const quote = await client.estimateTransactionFees({
    leaderTimeunitsAllocation: 100n,
    validatorTimeunitsAllocation: 200n,
    appealRounds: 0n,
    rotations: [5n],
  });
  if (quote.feeValue > 250000000000000000n) {
    throw new Error("fee quote exceeds 0.25 GEN cap");
  }
  const hash = await client.writeContract({
    address,
    functionName,
    args,
    leaderOnly: false,
    consensusMaxRotations: 5,
    fees: { distribution: quote.distribution, feeValue: quote.feeValue },
  });
  console.log(functionName, "tx:", hash);
  const receipt = await client.waitForTransactionReceipt({
    hash,
    waitUntil: "decided",
    interval: 5000,
    retries: 60,
  });
  console.log(functionName, "status:", receipt.status_name, receipt.result_name);
  return receipt;
}

console.log(
  "milestone:",
  await client.readContract({ address, functionName: "get_milestone", args: [] }),
);
await write("submit_evidence", [
  "https://github.com/shohag69g/genlayer-milestone-judge",
  "Shipped MilestoneJudge: a public GitHub repo with README, a working " +
    "GenLayer Intelligent Contract deployed on Studionet, local tests, " +
    "and deploy/demo scripts with a usage guide.",
]);
await write("review_submission", [0]);
console.log(
  "submission 0:",
  await client.readContract({
    address,
    functionName: "get_submission",
    args: [0],
  }),
);
