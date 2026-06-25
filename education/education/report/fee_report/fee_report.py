# Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe import _

def execute(filters=None):
    data = get_data(filters)
    columns = get_columns()
    return columns, data

def get_columns():
    return [
        _("Admission Number") + ":Data/Student:180",
        _("Student Name") + ":Data:150",
        _("Institute") + ":Data:150",
        _("Academic Year") + ":Data:150",
        _("Semester") + ":Data:150",
        _("Student Category") + ":Data:200",
        _("Total Amount") + ":Currency:120",
        _("Concession Amount") + ":Currency:120",
        _("Paid Amount") + ":Currency:120",
        _("Due Amount") + ":Currency:150",
        _("Excess Amount") + ":Currency:150",
        _("Remarks") + ":Data:200",
    ]

def get_data(filters):
    data = {}
    fees = get_fees(filters)
    processed_advance_fees = set()

    for f in fees:
        paid = f.grand_total - f.outstanding_amount
        reg = frappe.db.get_value("Student", {'name': f.student}, ['custom_registration_number'])
        excess = 0

        concession_amount = frappe.db.sql("""
            SELECT SUM(concession_amount)
            FROM `tabConcession`
            WHERE student = %s AND fees = %s AND docstatus = 1
        """, (f.student, f.name))[0][0] or 0

        # Advance fees logic
        if frappe.db.exists("Advance Fees", {'registration_number': reg}):
            collection = frappe.db.get_value("Advance Fees", {'registration_number': reg}, ['name'])
            if collection not in processed_advance_fees:
                fee = frappe.get_doc("Advance Fees", collection)
                for i in fee.advance_payment:
                    if i.adjusted == 0:
                        excess += i.balance_amount
                processed_advance_fees.add(collection)

        if f.student not in data:
            adm_no = frappe.db.get_value("Student", {'name': f.student}, ['custom_admission_number'])
            if adm_no:
                admission = frappe.db.get_value("Admission", {'name': adm_no}, ['admission_number'])
            else:
                admission = ''
            sem=frappe.db.get_value('Academic Term',{'name': f.academic_term},['custom_semester'])
            if not sem:
                sem=0
            data[f.student] = {
                "admission": admission,
                "student_name": f.student_name,
                "custom_institute": f.custom_institute,
                "academic_term": f.academic_year or '-',
                "semester":sem,
                "student_category": f.student_category,
                "grand_total": f.grand_total or 0,
                "concession": concession_amount,
                "paid": paid or 0,
                "outstanding_amount": f.outstanding_amount or 0,
                "excess": excess or 0,
                "remarks": f.custom_remarks or ""
            }
        else: 
            data[f.student]["grand_total"] += f.grand_total or 0
            data[f.student]["concession"] += concession_amount
            data[f.student]["paid"] += paid or 0
            data[f.student]["outstanding_amount"] += f.outstanding_amount or 0
            data[f.student]["excess"] += excess or 0
            if f.custom_remarks:
                data[f.student]["remarks"] += (", " if data[f.student]["remarks"] else "") + f.custom_remarks

    result = [] 
    for student, values in data.items():
        row = [
            values['admission'],
            values["student_name"],
            values["custom_institute"],
            values["academic_term"],
            values["semester"],
            values["student_category"],
            values["grand_total"]+values["concession"],
            values["concession"],
            values["paid"],
            values["outstanding_amount"],
            values["excess"],
            values["remarks"]
        ]
        result.append(row)

    return result


# def get_fees(filters):
#     conditions = ''
#     if filters.institution:
#         conditions += "and custom_institute = '%s' " % (filters.institution)
#     if filters.program_wise:
#         conditions += "and program = '%s' " % (filters.program_wise)
#     if filters.student:
#         conditions += "and student = '%s' " % (filters.student)
#     if filters.academic_wise:
#         conditions += "and academic_year = '%s' " % (filters.academic_wise)
#     if filters.academic_term:
#         conditions += "and academic_term = '%s' " % (filters.academic_term)
#     query = f"select * from `tabFees` where docstatus = 1 {conditions} order by student ASC"
#     fees = frappe.db.sql(query, as_dict=True)
#     return fees
def get_fees(filters):
    conditions = ''
    params = []

    if filters.institution:
        conditions += "AND f.custom_institute = %s "
        params.append(filters.institution)

    if filters.program_wise:
        conditions += "AND f.program = %s "
        params.append(filters.program_wise)

    if filters.student:
        conditions += "AND f.student = %s "
        params.append(filters.student)

    if filters.academic_wise:
        conditions += "AND f.academic_year = %s "
        params.append(filters.academic_wise)

    if filters.academic_term:
        conditions += "AND f.academic_term = %s "
        params.append(filters.academic_term)

    if filters.admission:
        conditions += "AND s.custom_admission_number = %s "
        params.append(filters.admission)
    
    if filters.student_category:
        conditions += "AND f.student_category = %s "
        params.append(filters.student_category)

    if filters.sem:
        conditions += "AND at.custom_semester = %s "
        params.append(filters.sem)

    conditions += "AND s.enabled = 1 "
    # query = f"""
    #     SELECT f.*
    #     FROM `tabFees` f
    #     LEFT JOIN `tabStudent` s ON s.name = f.student
    #     WHERE f.docstatus = 1 {conditions}
    #     ORDER BY s.custom_admission_number ASC
    # """
    query = f"""
        SELECT f.*
        FROM `tabFees` f
        LEFT JOIN `tabStudent` s ON s.name = f.student
        LEFT JOIN `tabAcademic Term` at ON at.name = f.academic_term
        WHERE f.docstatus = 1 {conditions}
        ORDER BY s.custom_admission_number ASC
    """


    fees = frappe.db.sql(query, params, as_dict=True)
    return fees


# Copyright (c) 2025, Frappe Technologies Pvt. Ltd.
# For license information, please see license.txt

# import frappe
# from frappe import _


# def execute(filters=None):
#     columns = get_columns()
#     data = get_data(filters)
#     return columns, data


# def get_columns():
#     return [
#         _("Admission Number") + ":Data/Student:180",
#         _("Student Name") + ":Data:150",
#         _("Institute") + ":Data:150",
#         _("Academic Year") + ":Data:150",
#         _("Semester") + ":Data:150",
#         _("Student Category") + ":Data:200",
#         _("Total Amount") + ":Currency:120",
#         _("Concession Amount") + ":Currency:120",
#         _("Paid Amount") + ":Currency:120",
#         _("Due Amount") + ":Currency:150",
#         _("Excess Amount") + ":Currency:150",
#         _("Remarks") + ":Data:150",
#     ]


# def get_data(filters):
#     data = {}
#     fees = get_fees(filters)
#     processed_advance_fees = set()

#     for f in fees:

#         paid = (f.grand_total or 0) - (f.outstanding_amount or 0)
#         excess = 0
#         remarks = ""

#         # ---------------- Student Details ----------------
#         student_doc = frappe.get_doc("Student", f.student)

#         program_changed = student_doc.custom_is_program_changed
#         new_program = student_doc.custom_program
#         previous_program = student_doc.custom_previous_program
#         changed_sem = student_doc.custom_sem__batch_ or 0

#         # Current Semester
#         sem = frappe.db.get_value(
#             "Academic Term",
#             {"name": f.academic_term},
#             ["custom_semester"]
#         ) or 0

#         # ---------------- Concession ----------------
#         concession_amount = frappe.db.sql("""
#             SELECT SUM(concession_amount)
#             FROM `tabConcession`
#             WHERE student = %s AND fees = %s AND docstatus = 1
#         """, (f.student, f.name))[0][0] or 0

#         # ---------------- Advance Fees ----------------
#         reg = student_doc.custom_registration_number

#         if frappe.db.exists("Advance Fees", {'registration_number': reg}):
#             collection = frappe.db.get_value(
#                 "Advance Fees",
#                 {'registration_number': reg},
#                 ['name']
#             )

#             if collection not in processed_advance_fees:
#                 fee = frappe.get_doc("Advance Fees", collection)
#                 for i in fee.advance_payment:
#                     if i.adjusted == 0:
#                         excess += i.balance_amount

#                 processed_advance_fees.add(collection)

#         # ---------------- Program Change Logic ----------------
#         due_amount = f.outstanding_amount or 0

#         if program_changed:

#             # Case 1: Semester before changed semester
#             if sem < changed_sem:
#                 remarks = "Program Changed"
#                 due_amount = 0

#             # Case 2: Previous Program Match
#             if previous_program and f.program == previous_program:
#                 remarks = "Program Changed"
#                 due_amount = 0

#         # ---------------- Insert / Accumulate ----------------
#         if f.student not in data:

#             adm_no = student_doc.custom_admission_number

#             if adm_no:
#                 admission = frappe.db.get_value(
#                     "Admission",
#                     {'name': adm_no},
#                     ['admission_number']
#                 )
#             else:
#                 admission = ''

#             data[f.student] = {
#                 "admission": admission,
#                 "student_name": f.student_name,
#                 "custom_institute": f.custom_institute,
#                 "academic_term": f.academic_year or '-',
#                 "semester": sem,
#                 "student_category": f.student_category,
#                 "grand_total": f.grand_total or 0,
#                 "concession": concession_amount,
#                 "paid": paid,
#                 "outstanding_amount": due_amount,
#                 "excess": excess,
#                 "remarks": remarks
#             }

#         else:
#             data[f.student]["grand_total"] += f.grand_total or 0
#             data[f.student]["concession"] += concession_amount
#             data[f.student]["paid"] += paid
#             data[f.student]["outstanding_amount"] += due_amount
#             data[f.student]["excess"] += excess

#             # If any semester marked program changed → keep remark
#             if remarks:
#                 data[f.student]["remarks"] = remarks

#     # ---------------- Final Result ----------------
#     result = []

#     for student, values in data.items():
#         row = [
#             values['admission'],
#             values["student_name"],
#             values["custom_institute"],
#             values["academic_term"],
#             values["semester"],
#             values["student_category"],
#             values["grand_total"] + values["concession"],
#             values["concession"],
#             values["paid"],
#             values["outstanding_amount"],
#             values["excess"],
#             values.get("remarks", "")
#         ]
#         result.append(row)

#     return result


# def get_fees(filters):
#     conditions = ''
#     params = []

#     if filters.institution:
#         conditions += "AND f.custom_institute = %s "
#         params.append(filters.institution)

#     if filters.program_wise:
#         conditions += "AND f.program = %s "
#         params.append(filters.program_wise)

#     if filters.student:
#         conditions += "AND f.student = %s "
#         params.append(filters.student)

#     if filters.academic_wise:
#         conditions += "AND f.academic_year = %s "
#         params.append(filters.academic_wise)

#     if filters.academic_term:
#         conditions += "AND f.academic_term = %s "
#         params.append(filters.academic_term)

#     if filters.admission:
#         conditions += "AND s.custom_admission_number = %s "
#         params.append(filters.admission)

#     if filters.student_category:
#         conditions += "AND f.student_category = %s "
#         params.append(filters.student_category)

#     conditions += "AND s.enabled = 1 "

#     query = f"""
#         SELECT f.*
#         FROM `tabFees` f
#         LEFT JOIN `tabStudent` s ON s.name = f.student
#         WHERE f.docstatus = 1 {conditions}
#         ORDER BY s.custom_admission_number ASC
#     """

#     fees = frappe.db.sql(query, params, as_dict=True)
#     return fees
