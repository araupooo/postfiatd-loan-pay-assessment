# Postfiatd LoanPay Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit. Constant: Protocol.h L195 loanPaymentsPerFeeIncrement = 5.

## Source inventory
- `src/xrpld/app/tx/detail/LoanPay.cpp` L27-L50 preflight: zero LoanID temINVALID; non-positive amount temBAD_AMOUNT; Late/Full/Overpayment flags mutually exclusive (popcount > 1 temINVALID_FLAG).
- LoanPay.cpp L52-L128 calculateBaseFee: full/late = normal cost; otherwise fee increments scale with estimated payments covered (one base fee per 5 payments, rounding up, minimum 1).
- LoanPay.cpp L130-L230 preclaim: loan missing tecNO_ENTRY; non-borrower tecNO_PERMISSION; overpayment flag without loan opt-in temINVALID_FLAG; paid-off loan tecKILLED; broker/vault missing tefBAD_LEDGER; wrong asset tecWRONG_ASSET; frozen borrower / deep-frozen vault / auth gates; full stated amount must be held (no partial-payment support) tecINSUFFICIENT_FUNDS.

## Findings
- F1 (medium): multi-payment catch-up is fee-scaled per 5 payments — compute cost internalised.
- F2 (low): overpayment requires loan-level opt-in flag.
- F3 (low): stated amount must be fully held even if loan takes less.
- F4 (info): paid-off loan payment returns tecKILLED, not success.

## Claim-to-evidence index
- Preflight flags: [source-derived] LoanPay.cpp#L27-L50; cases zero-loan-id, amount-zero, two-flags, one-flag-ok, no-flag-ok.
- Fee scaling: [modelled] LoanPay.cpp#L52-L128, Protocol.h#L195; cases fee-single-payment, fee-five-payments, fee-six-payments, fee-fifty-payments.
- Preclaim gates: [source-derived] LoanPay.cpp#L130-L230; cases loan-missing, not-borrower, overpay-not-allowed, already-paid-off, wrong-asset, insufficient-balance, pay-ok.
- Account deletion interaction: [source-derived] gone loan tecNO_ENTRY; case account-deletion-loan-gone. [unsupported] live deleted-loan state.
- Resource exhaustion: [modelled] fee-bounded payment count; cases resource-exhaustion-1000-pays, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/loanpay.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
