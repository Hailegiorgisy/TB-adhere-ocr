from typing import Any, Dict, List
from gateways.base import SMSGateway


class AdherenceScheduler:
    """Schedules and dispatches risk-stratified medication reminders for active TB cohorts."""

    def __init__(self, gateway: SMSGateway):
        self.gateway = gateway

    def generate_reminder_message(
        self,
        patient_label: str,
        drug_name: str,
        risk_tier: str = "STANDARD",
    ) -> str:
        if risk_tier == "HIGH":
            return (
                f"[HIGH-PRIORITY TB CARE] Hello {patient_label}, please take your daily dose of "
                f"{drug_name} today. Reply 1 after taking your dose or call your clinic if you need support."
            )
        return (
            f"Hello {patient_label}, this is your clinical health reminder to take your scheduled "
            f"dose of {drug_name}."
        )

    def generate_supporter_alert(self, tb_register_no: str, hc_code: str) -> str:
        return (
            f"[TB-Guard Supporter Alert] Patient {tb_register_no} ({hc_code}) is flagged HIGH LTFU risk. "
            f"Please check in today to support their daily TB medication adherence."
        )

    def dispatch_for_enrollment(self, enrollment: Dict[str, Any]) -> List[Dict[str, Any]]:
        dispatched: List[Dict[str, Any]] = []
        risk_tier = enrollment.get("risk_tier") or enrollment.get("riskTier") or "STANDARD"
        patient_phone = enrollment.get("patient_phone") or enrollment.get("patientPhone") or ""
        supporter_phone = enrollment.get("supporter_phone") or enrollment.get("supporterPhone") or ""
        reg_no = enrollment.get("tb_register_no") or enrollment.get("tbRegisterNo") or "Patient"
        hc_code = enrollment.get("hc_code") or enrollment.get("hcCode") or "CLINIC"
        regimen_name = enrollment.get("regimen_name") or "TB Regimen"

        if patient_phone:
            msg = self.generate_reminder_message(reg_no, regimen_name, risk_tier=risk_tier)
            res = self.gateway.send_sms(patient_phone, msg)
            dispatched.append({"role": "PATIENT", "to": patient_phone, "message": msg, **res})

        if risk_tier == "HIGH" and supporter_phone:
            sup_msg = self.generate_supporter_alert(reg_no, hc_code)
            sup_res = self.gateway.send_sms(supporter_phone, sup_msg)
            dispatched.append({"role": "SUPPORTER", "to": supporter_phone, "message": sup_msg, **sup_res})

        return dispatched

    def process_due_reminders(self, patients: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        dispatched: List[Dict[str, Any]] = []
        for p in patients:
            if "patient_phone" in p or "patientPhone" in p:
                dispatched.extend(self.dispatch_for_enrollment(p))
            else:
                msg = self.generate_reminder_message(p["name"], p["regimen"], risk_tier=p.get("risk_tier", "STANDARD"))
                result = self.gateway.send_sms(p["phone"], msg)
                dispatched.append({"role": "PATIENT", "to": p["phone"], "message": msg, **result})
        return dispatched
