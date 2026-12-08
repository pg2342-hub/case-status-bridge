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
        "Renew online by {due}",
        "Your benefits end on {period_end}. Send the renewal by {due} so they can keep coming without a gap. "
        "DES will then send you an interview notice with a date or a number to call.",
        "Renueve en línea a más tardar el {due}",
        "Sus beneficios terminan el {period_end}. Envíe la renovación a más tardar el {due} para que puedan seguir "
        "sin interrupción. Después, DES le enviará un aviso de entrevista con una fecha o un número para llamar.",
    ),
    "renew_late": (
        "Your renewal is late. Send it now.",
        "The renewal was due earlier this month. If you send it by {period_end}, DES can still look at it. "
        "Your benefits may stop for a short time.",
        "Su renovación está atrasada. Envíela ya.",
        "La fecha ya pasó. Si la envía a más tardar el {period_end}, DES todavía puede revisarla. "
        "Sus beneficios podrían parar por un tiempo.",
    ),
    "schedule_interview": (
        "Call DES about your interview",
        "DES got your renewal. You still need a short phone interview. If you have no interview date yet, "
        "call {phone_i} by {due}.",
        "Llame a DES sobre su entrevista",
        "DES recibió su renovación. Todavía necesita una entrevista corta por teléfono. Si no tiene fecha, "
        "llame al {phone_i} a más tardar el {due}.",
    ),
    "attend_interview": (
        "Your interview is on {due}",
        "DES will call you on {due}. Keep your phone close and answer calls you don't know.",
        "Su entrevista es el {due}",
        "DES le llamará el {due}. Tenga su teléfono cerca y conteste los números que no conoce.",
    ),
    "interview_check": (
        "Did DES call you on {appointment}?",
        "If you did not have your interview, call {phone_i} by {due}. Without it, your benefits will stop.",
        "¿DES le llamó el {appointment}?",
        "Si no tuvo su entrevista, llame al {phone_i} a más tardar el {due}. Sin ella, sus beneficios van a parar.",
    ),
    "reschedule_interview": (
        "You missed your interview. Call to set a new one.",
        "Call {phone_i} by {due}. If the interview is not done by then, your benefits will stop.",
        "Perdió su entrevista. Llame para hacer otra cita.",
        "Llame al {phone_i} a más tardar el {due}. Si no hace la entrevista, sus beneficios van a parar.",
    ),
    "send_documents": (
        "Send {n_papers} to DES by {due}",
        "DES needs these to finish your case: {items}. Upload a photo of each one on the DES site, or bring them "
        "to a DES office.",
        "Envíe {n_papers} a DES a más tardar el {due}",
        "DES necesita esto para terminar su caso: {items}. Suba una foto de cada documento en el sitio de DES "
        "o llévelos a una oficina de DES.",
    ),
    "documents_overdue": (
        "DES is still waiting for {n_papers}",
        "They were due on {due} and DES has not marked them received: {items}. Send them now, or call {phone_g} "
        "to ask what to do.",
        "DES todavía espera {n_papers}",
        "La fecha era el {due} y DES no los ha recibido: {items}. Envíelos ya o llame al {phone_g} para "
        "preguntar qué hacer.",
    ),
    "return_mac_form": (
        "Answer the check-in form by {due}",
        "DES sent a short form about changes in your home. Answer it by {due}. If DES gets no answer, "
        "your case closes on {closes_on}.",
        "Conteste el formulario de revisión a más tardar el {due}",
        "DES le envió un formulario corto sobre cambios en su hogar. Contéstelo a más tardar el {due}. "
        "Si DES no recibe respuesta, su caso se cierra el {closes_on}.",
    ),
    "reinstate_after_mac": (
        "Your benefits stopped. You may be able to restart them.",
        "They stopped because DES did not get the check-in form. Send it by {due} and DES can restart them "
        "without a new application.",
        "Sus beneficios pararon. Quizás pueda recuperarlos.",
        "Pararon porque DES no recibió el formulario de revisión. Envíelo a más tardar el {due} y DES puede "
        "reanudarlos sin una nueva solicitud.",
    ),
    "reopen_after_renewal_lapse": (
        "Your benefits may have stopped. Finish your renewal by {due}.",
        "You do not need to start over. Finish the steps DES asked for by {due}. "
        "If you still qualify, benefits start again from the day you finish.",
        "Sus beneficios pudieron haber parado. Termine su renovación a más tardar el {due}.",
        "No necesita empezar de nuevo. Termine lo que DES le pidió a más tardar el {due}. "
        "Si todavía califica, los beneficios vuelven desde el día en que termine.",
    ),
    "reapply": (
        "Apply again to get food benefits",
        "Your case is closed and the time to restart it has passed. You can apply online or at a DES office.",
        "Solicite de nuevo sus beneficios de comida",
        "Su caso está cerrado y ya pasó el tiempo para reanudarlo. Puede solicitar en línea o en una oficina de DES.",
    ),
    "case_closed_call": (
        "Your case is closed. Call DES.",
        "Call {phone_g} to find out why and what to do next.",
        "Su caso está cerrado. Llame a DES.",
        "Llame al {phone_g} para saber por qué y qué hacer.",
    ),
    "review_benefit_change": (
        "Your benefit is going from ${amount_before} to ${amount_after}",
        "If you think this is wrong, ask DES for a hearing by {due} to keep your current amount while you wait. "
        "If DES wins the hearing, you may have to pay it back. You have until {hearing_by} to ask. "
        "Call {phone_g} to ask how.",
        "Su beneficio baja de ${amount_before} a ${amount_after}",
        "Si cree que es un error, pida una audiencia a más tardar el {due} para seguir recibiendo la cantidad actual "
        "mientras espera. Si DES gana, quizás tenga que devolverla. Tiene hasta el {hearing_by} para pedirla. "
        "Llame al {phone_g} para saber cómo.",
    ),
    "hearing_still_open": (
        "You can still ask for a hearing until {due}",
        "Your benefit changed from ${amount_before} to ${amount_after}. If you think this is wrong, call {phone_g} "
        "to ask how to request a hearing.",
        "Todavía puede pedir una audiencia hasta el {due}",
        "Su beneficio cambió de ${amount_before} a ${amount_after}. Si cree que es un error, llame al {phone_g} "
        "para saber cómo pedir una audiencia.",
    ),
    "report_work_hours": (
        "Meet the work rule this month",
        "You can get food benefits for 3 months in 3 years without meeting the work rule. You have used "
        "{months_used}. To keep them, work or join a work program for 80 hours this month, or tell DES if an "
        "exception fits you.",
        "Cumpla la regla de trabajo este mes",
        "Puede recibir beneficios de comida 3 meses en 3 años sin cumplir la regla de trabajo. Ya usó "
        "{months_used}. Para seguir recibiéndolos, trabaje o participe en un programa de trabajo 80 horas este "
        "mes, o dígale a DES si le aplica una excepción.",
    ),
    "waiting_on_des": (
        "DES is reviewing your renewal",
        "There is nothing for you to send right now. You will see it here when DES decides.",
        "DES está revisando su renovación",
        "No tiene nada que enviar por ahora. Lo verá aquí cuando DES decida.",
    ),
    "mac_form_coming": (
        "Nothing to do now",
        "A short check-in form comes around {due}. It will show here.",
        "No tiene que hacer nada ahora",
        "Un formulario corto de revisión llegará alrededor del {due}. Aparecerá aquí.",
    ),
    "renewal_notice_coming": (
        "Nothing to do now",
        "Your renewal notice comes around {due}. It will show here.",
        "No tiene que hacer nada ahora",
        "Su aviso de renovación llegará alrededor del {due}. Aparecerá aquí.",
    ),
    "all_set": ("You are all set", "Nothing is due.", "Todo está al día", "No tiene nada pendiente."),
}

CHANNEL = {
    "online": ("Renew online", "Renovar en línea"),
    "online_or_office": ("Finish online", "Terminar en línea"),
    "online_upload_or_office": ("Upload on the DES site", "Subir en el sitio de DES"),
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
    for k in ("period_end", "closes_on", "hearing_by", "closed_on", "appointment"):
        if k in f:
            f[k] = say_date(date.fromisoformat(f[k]), lang)
    if "items" in f:
        names = [ITEM_NAMES[x][0 if lang == "en" else 1] for x in f["items"]]
        f["n_items"] = len(names)
        k = len(names)
        f["n_papers"] = (f"{k} document" + ("s" if k != 1 else "")) if lang == "en" else (f"{k} documento" + ("s" if k != 1 else ""))
        f["items"] = "; ".join(n[0].lower() + n[1:] for n in names)
    f["phone_i"] = az.PHONE_INTERVIEW
    f["phone_g"] = az.PHONE_GENERAL
    title, body = T[step["kind"]][i], T[step["kind"]][i + 1]
    return {"title": title.format(**f), "body": body.format(**f),
            "button": CHANNEL[step["channel"]][0 if lang == "en" else 1]}
