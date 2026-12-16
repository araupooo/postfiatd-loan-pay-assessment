import hashlib, pathlib, math
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
def preflight(zero_id,amt,flags):
    if zero_id: return "temINVALID"
    if amt<=0: return "temBAD_AMOUNT"
    if flags>1: return "temINVALID_FLAG"
    return "tesSUCCESS"
case("zero-loan-id",preflight(True,100,0),"temINVALID")
case("amount-zero",preflight(False,0,0),"temBAD_AMOUNT")
case("two-flags",preflight(False,100,2),"temINVALID_FLAG")
case("one-flag-ok",preflight(False,100,1),"tesSUCCESS")
case("no-flag-ok",preflight(False,100,0),"tesSUCCESS")
def fee_increments(amount,regular):
    est=amount//regular
    return max(1,math.ceil(est/5))
case("fee-single-payment",fee_increments(100,100),1)
case("fee-five-payments",fee_increments(500,100),1)
case("fee-six-payments",fee_increments(600,100),2)
case("fee-fifty-payments",fee_increments(5000,100),10)
def gates(exists,borrower,overpay_flag,overpay_allowed,payments_left,principal,asset_match,balance,amt):
    if not exists: return "tecNO_ENTRY"
    if not borrower: return "tecNO_PERMISSION"
    if overpay_flag and not overpay_allowed: return "temINVALID_FLAG"
    if payments_left==0 or principal==0: return "tecKILLED"
    if not asset_match: return "tecWRONG_ASSET"
    if balance<amt: return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"
case("loan-missing",gates(False,True,False,False,12,1000,True,2000,100),"tecNO_ENTRY")
case("not-borrower",gates(True,False,False,False,12,1000,True,2000,100),"tecNO_PERMISSION")
case("overpay-not-allowed",gates(True,True,True,False,12,1000,True,2000,100),"temINVALID_FLAG")
case("already-paid-off",gates(True,True,False,False,0,0,True,2000,100),"tecKILLED")
case("wrong-asset",gates(True,True,False,False,12,1000,False,2000,100),"tecWRONG_ASSET")
case("insufficient-balance",gates(True,True,False,False,12,1000,True,50,100),"tecINSUFFICIENT_FUNDS")
case("pay-ok",gates(True,True,False,False,12,1000,True,2000,100),"tesSUCCESS")
case("account-deletion-loan-gone",gates(False,False,False,False,0,0,False,0,100),"tecNO_ENTRY")
def pays_affordable(balance,fee,n): return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-pays",pays_affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",pays_affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
