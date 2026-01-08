import frappe
import json

@frappe.whitelist(allow_guest=True)
def get_designation_questions(job_opening):
    if not job_opening:
        return []

    designation = frappe.db.get_value(
        "Job Opening", job_opening, "designation"
    )

    if not designation:
        return []

    return frappe.get_all(
        "Job Applicant Questionnaire",
        filters={"parent": designation},
        fields=["question", "question_type", "mandatory"],
        order_by="idx"
    )


def save_questionnaire_responses(doc, method):
    if not doc.custom_screening_responses_json:
        return

    responses = json.loads(doc.custom_screening_responses_json)
    frappe.errprint(responses)

    doc.set("custom_job_applicant_response", [])

    for row in responses:
        question = row.get("question")
        answer = (row.get("answer") or "").strip()
        mandatory = int(row.get("mandatory") or 0)

        if mandatory and not answer:
            frappe.throw(f"Mandatory question not answered: {question}")

        doc.append("custom_job_applicant_response", {
            "question": question,
            "answer": answer,
            "mandatory": mandatory
        })