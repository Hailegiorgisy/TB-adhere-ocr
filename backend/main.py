from gateways.mock_dispatcher import DryRunMockSMSDispatcher
from services.scheduling_engine import AdherenceScheduler


def main():
    print("Initializing adhere2Regimen Adherence Monitoring Service...")
    dispatcher = DryRunMockSMSDispatcher()
    scheduler = AdherenceScheduler(gateway=dispatcher)

    test_cohort = [
        {
            "hcCode": "AA-KK-W08",
            "tbRegisterNo": "042/26",
            "patientPhone": "+251911000001",
            "supporterPhone": "+251912987654",
            "regimen_name": "2RHZE / 4RH (Standard First-Line TB)",
            "riskTier": "HIGH",
        },
        {
            "hcCode": "AA-KK-W08",
            "tbRegisterNo": "043/26",
            "patientPhone": "+251911000002",
            "supporterPhone": "",
            "regimen_name": "Bedaquiline + Pretomanid + Linezolid (DR-TB)",
            "riskTier": "STANDARD",
        },
    ]

    print("Processing risk-stratified medication adherence trigger cycle:")
    results = scheduler.process_due_reminders(test_cohort)
    print(f"Cycle completed: {len(results)} alerts successfully dispatched via dry-run mock layer.")


if __name__ == "__main__":
    main()
