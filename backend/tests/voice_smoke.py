import httpx
from uuid import uuid4
from decimal import Decimal

base = "http://localhost:8000/api/v1"
session = str(uuid4())

with httpx.Client(timeout=150) as client:

    def send(transcript):
        response = client.post(
            f"{base}/conversation/message",
            json={
                "session_id": session,
                "transcript": transcript,
            },
        )
        response.raise_for_status()
        data = response.json()
        print("AI:", data["message"])
        return data

    response = client.get(f"{base}/customers")
    response.raise_for_status()

    customer = next(
        c for c in response.json()
        if c["name"] == "Ramesh"
    )

    def balance():
        response = client.get(
            f"{base}/customers/{customer['id']}/balance"
        )
        response.raise_for_status()
        return Decimal(response.json()["outstanding_balance"])

    initial = balance()
    print("Initial balance:", initial)

    assert initial >= Decimal("100"), "Insufficient balance"

    result = send("रमेश का कितना उधार बाकी है")

    assert result["status"] == "completed"
    assert Decimal(result["balance"]) == initial

    print("PASS: Hindi balance inquiry")

    result = send("रमेश ने सौ रुपए वापस दिया")

    assert result["status"] == "awaiting_confirmation"
    assert result["pending"]["kind"] == "repayment"
    assert result["pending"]["customer_id"] == customer["id"]
    assert Decimal(result["pending"]["amount"]) == Decimal("100")
    assert balance() == initial

    print("PASS: Pending repayment without financial write")

    result = send("हाँ कर दो")

    assert result["status"] == "completed"
    assert balance() == initial - Decimal("100")

    print("PASS: Hindi confirmation and repayment")

    result = send("हाँ कर दो")

    assert result["status"] == "clarification_required"
    assert balance() == initial - Decimal("100")

    print("PASS: Duplicate confirmation protection")

    result = send("रमेश ने 200 रुपये का उधार लिया")

    assert result["status"] == "awaiting_confirmation"

    result = send("कैंसल करो")

    assert result["status"] == "cancelled"
    assert balance() == initial - Decimal("100")

    print("PASS: Hindi cancellation")
    print("Final balance:", balance())
    print("ALL INTEGRATION TESTS PASSED")
