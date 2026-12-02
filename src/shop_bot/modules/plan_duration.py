"""Subscription periods shared by the admin, bot and WebApp.

Legacy monthly plans use 30 days per month. Day plans keep months=0 and
store their exact period in the existing duration_days column.
"""


def normalize_period(months=0, duration_days=None):
    if duration_days not in (None, '', 0, '0'):
        days = int(str(duration_days))
        if days < 1:
            raise ValueError('Срок тарифа должен быть больше нуля')
        return 0, days
    months = int(str(months or 0))
    if months < 1:
        raise ValueError('Срок тарифа должен быть больше нуля')
    return months, None


def period_from_form(form):
    unit = form.get('duration_unit')
    if unit is None:  # Existing admin integrations can still submit months.
        return normalize_period(form.get('months'), form.get('duration_days'))
    if unit not in {'days', 'months'}:
        raise ValueError('Выберите дни или месяцы')
    value = int(str(form.get('duration_value') or 0))
    if value < 1:
        raise ValueError('Срок тарифа должен быть больше нуля')
    return normalize_period(value if unit == 'months' else 0, value if unit == 'days' else None)


def plan_days(plan):
    months, days = normalize_period(plan.get('months'), plan.get('duration_days'))
    return days or months * 30


def period_label(plan):
    if plan.get('duration_days'):
        days = plan_days(plan)
        suffix = 'день' if days % 10 == 1 and days % 100 != 11 else (
            'дня' if days % 10 in (2, 3, 4) and days % 100 not in (12, 13, 14) else 'дней')
        return f'{days} {suffix}'
    months, _ = normalize_period(plan.get('months'))
    return f'{months} мес.'
