"""Household-facing words for each next step, in English and Spanish.

Short sentences, one action, the date in words. Reading level is checked in tests.
"""
from __future__ import annotations

from datetime import date

from . import policy_az as az

MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August",
             "September", "October", "November", "December"]
MONTHS_ES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
             "septiembre", "octubre", "noviembre", "diciembre"]
DAYS_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAYS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def say_date(d: date, lang: str) -> str:
    if lang == "es":
        return f"{DAYS_ES[d.weekday()]} {d.day} de {MONTHS_ES[d.month - 1]}"
    return f"{DAYS_EN[d.weekday()]}, {MONTHS_EN[d.month - 1]} {d.day}"


ITEM_NAMES = {
    "pay_stubs": ("Pay stubs for the last 30 days", "Talones de pago de los últimos 30 días"),
    "rent_receipt": ("Your rent receipt or lease", "Su recibo de renta o contrato"),
    "utility_bill": ("A recent utility bill", "Una factura reciente de luz, gas o agua"),
    "id": ("A photo ID", "Una identificación con foto"),
    "childcare_cost": ("Proof of child care costs", "Prueba de lo que paga por cuidado de niños"),
    "medical_cost": ("Medical bills over $35 a month", "Gastos médicos de más de $35 al mes"),
}

T = {
    "renew": (
        "Renew your food benefits by {due}",
        "Your benefits end on {period_end}. Fill out the renewal by {due} so they keep coming without a gap. "
        "After that, DES will set up a phone interview.",
        "Renueve sus beneficios de comida antes del {due}",
        "Sus beneficios terminan el {period_end}. Llene la renovación antes del {due} para no perder ni un mes. "
        "Después, DES le dará una cita por teléfono.",
    ),
    "renew_late": (
        "Your renewal is late. Send it now.",
        "The renewal was due on the 15th. If you send it before {period_end}, DES can still look at it. "
        "Your benefits may stop for a short time.",
        "Su renovación está atrasada. Envíela ya.",
        "La fecha era el día 15. Si la envía antes del {period_end}, DES todavía puede revisarla. "
        "Sus beneficios podrían parar por un tiempo.",
    ),
    "schedule_interview": (
        "Call DES to set up your interview",
        "DES got your renewal. You still need a short phone interview before {due}. Call {phone_i} to set it up.",
        "Llame a DES para hacer su cita",
        "DES recibió su renovación. Todavía necesita una entrevista corta por teléfono antes del {due}. "
        "Llame al {phone_i}.",
    ),
    "attend_interview": (
        "Your interview is on {due}",
        "DES will call you on {due}. Keep your phone close. Save {phone_i} so you know it is them.",
        "Su entrevista es el {due}",
        "DES le llamará el {due}. Tenga su teléfono cerca. Guarde el número {phone_i} para reconocer la llamada.",
    ),
    "reschedule_interview": (
        "You missed your interview. Call to set a new one.",
        "Call {phone_i} before {due}. If the interview is not done by then, your benefits will stop.",
        "No tuvo su entrevista. Llame para hacer otra cita.",
        "Llame al {phone_i} antes del {due}. Si no hace la entrevista, sus beneficios van a parar.",
    ),
    "send_documents": (
        "Send {n_papers} to DES by {due}",
        "DES needs these to finish your case: {items}. Upload a photo of each one, or bring them to a DES office.",
        "Envíe {n_papers} a DES antes del {due}",
        "DES necesita esto para terminar su caso: {items}. Suba una foto de cada uno o llévelos a una oficina de DES.",
    ),
    "return_mac_form": (
        "Answer the mid-year check-in by {due}",
        "DES sent a short form about changes in your home. Answer it by {due}. If no one answers, "
        "your benefits stop after {closes_on}.",
        "Conteste el formulario de mitad de año antes del {due}",
        "DES le envió un formulario corto sobre cambios en su hogar. Contéstelo antes del {due}. "
        "Si no lo contesta, sus beneficios paran después del {closes_on}.",
    ),
    "reinstate_after_mac": (
        "Your benefits stopped. You can still turn them back on.",
        "They stopped because the mid-year form was not returned. Send it by {due} and they start again. "
        "You do not need a new application.",
        "Sus beneficios pararon. Todavía puede recuperarlos.",
        "Pararon porque no llegó el formulario de mitad de año. Envíelo antes del {due} y vuelven a empezar. "
        "No necesita una nueva solicitud.",
    ),
    "reopen_after_renewal_lapse": (
        "Your benefits stopped. Finish your renewal by {due} to get them back.",
        "You do not need to start over. Finish the steps DES asked for by {due}. "
        "Benefits start again from the day you finish.",
        "Sus beneficios pararon. Termine su renovación antes del {due} para recuperarlos.",
        "No necesita empezar de nuevo. Termine lo que DES le pidió antes del {due}. "
        "Los beneficios vuelven desde el día en que termine.",
    ),
    "reapply": (
        "Apply again to get food benefits",
        "Your case is closed and the time to reopen it has passed. You can apply online or at a DES office.",
        "Solicite de nuevo sus beneficios de comida",
        "Su caso está cerrado y ya pasó el tiempo para abrirlo. Puede solicitar en línea o en una oficina de DES.",
    ),
    "review_benefit_change": (
        "Your benefit is going from ${amount_before} to ${amount_after}",
        "If you think this is wrong, call {phone_g} by {due}. Calling by then keeps your full amount while DES checks. "
        "You have until {hearing_by} to ask for a hearing.",
        "Su beneficio baja de ${amount_before} a ${amount_after}",
        "Si cree que es un error, llame al {phone_g} antes del {due}. Así sigue recibiendo la cantidad completa mientras "
        "DES revisa. Tiene hasta el {hearing_by} para pedir una audiencia.",
    ),
    "report_work_hours": (
        "Report your work hours by {due}",
        "You have used {months_used} of your 3 months without work hours. Report 80 hours of work, school or "
        "training this month, or tell DES if you should not have to.",
        "Reporte sus horas de trabajo antes del {due}",
        "Ya usó {months_used} de sus 3 meses sin horas de trabajo. Reporte 80 horas de trabajo, escuela o "
        "capacitación este mes, o dígale a DES si no le aplica.",
    ),
    "mac_form_coming": (
        "Nothing to do now",
        "A short check-in form comes around {due}. We will remind you.",
        "No tiene que hacer nada ahora",
        "Un formulario corto llegará alrededor del {due}. Le vamos a avisar.",
    ),
    "renewal_notice_coming": (
        "Nothing to do now",
        "Your renewal notice comes around {due}. We will remind you.",
        "No tiene que hacer nada ahora",
        "Su aviso de renovación llegará alrededor del {due}. Le vamos a avisar.",
    ),
    "waiting_on_des": (
        "DES is reviewing your renewal",
        "You have done your part. We will tell you as soon as DES decides.",
        "DES está revisando su renovación",
        "Usted ya hizo su parte. Le avisaremos cuando DES decida.",
    ),
    "all_set": ("You are all set", "Nothing is due.", "Todo está al día", "No tiene nada pendiente."),
}

CHANNEL = {
    "online": ("Renew online", "Renovar en línea"),
    "online_or_office": ("Finish online", "Terminar en línea"),
    "online_upload_or_office": ("Upload papers", "Subir papeles"),
    "online_or_phone": ("Answer online", "Contestar en línea"),
    "phone_interview": (f"Call {az.PHONE_INTERVIEW}", f"Llamar al {az.PHONE_INTERVIEW}"),
    "phone": (f"Call {az.PHONE_GENERAL}", f"Llamar al {az.PHONE_GENERAL}"),
    "none": ("", ""),
}


def render(step: dict, lang: str = "en") -> dict:
    i = 0 if lang == "en" else 2
    f = dict(step.get("facts", {}))
    if step.get("due"):
        f["due"] = say_date(date.fromisoformat(step["due"]), lang)
    for k in ("period_end", "closes_on", "hearing_by", "closed_on"):
        if k in f:
            f[k] = say_date(date.fromisoformat(f[k]), lang)
    if "items" in f:
        names = [ITEM_NAMES[x][0 if lang == "en" else 1] for x in f["items"]]
        f["n_items"] = len(names)
        k = len(names)
        f["n_papers"] = (f"{k} paper" + ("s" if k != 1 else "")) if lang == "en" else (f"{k} papel" + ("es" if k != 1 else ""))
        f["items"] = "; ".join(n[0].lower() + n[1:] for n in names)
    f["phone_i"] = az.PHONE_INTERVIEW
    f["phone_g"] = az.PHONE_GENERAL
    title, body = T[step["kind"]][i], T[step["kind"]][i + 1]
    return {"title": title.format(**f), "body": body.format(**f),
            "button": CHANNEL[step["channel"]][0 if lang == "en" else 1]}
