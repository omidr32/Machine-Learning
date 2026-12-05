from functools import lru_cache

import pandas as pd

from .config import DATASET_PATH

# User-facing labels and explanatory notes. The original CSV column names and
# values are preserved when answers are sent to the model.
QUESTION_META = {
    "age": ("سن", "سن پاسخ‌دهنده بر حسب سال.", "مشخصات فردی", "سال"),
    "gender": ("جنسیت ثبت‌شده در داده", "یکی از گزینه‌های موجود در مجموعه‌داده را انتخاب کنید.", "مشخصات فردی", None),
    "marital_status": ("وضعیت تأهل", "وضعیت متناظر با گزینه‌های مجموعه‌داده را انتخاب کنید.", "مشخصات فردی", None),
    "education_level": ("سطح تحصیلات", "یکی از سطوح تحصیلی تعریف‌شده در مجموعه‌داده را انتخاب کنید.", "مشخصات فردی", None),
    "employment_status": ("وضعیت اشتغال", "وضعیت متناظر با گزینه‌های مجموعه‌داده را انتخاب کنید.", "مشخصات فردی", None),
    "sleep_hours": ("میانگین ساعت خواب روزانه", "مقدار را بر اساس ساعت در شبانه‌روز وارد کنید.", "سبک زندگی", "ساعت در روز"),
    "physical_activity_hours_per_week": ("فعالیت بدنی هفتگی", "مجموع ساعت فعالیت بدنی در هفته.", "سبک زندگی", "ساعت در هفته"),
    "screen_time_hours_per_day": ("زمان استفاده از صفحه‌نمایش", "مجموع ساعت استفاده روزانه از صفحه‌نمایش.", "سبک زندگی", "ساعت در روز"),
    "social_support_score": ("امتیاز حمایت اجتماعی", "یک مقدار در بازه تعریف‌شده در مجموعه‌داده وارد کنید.", "سبک زندگی", "امتیاز"),
    "work_stress_level": ("سطح فشار کاری", "مقدار عددی مطابق مقیاس مجموعه‌داده.", "سبک زندگی", "امتیاز"),
    "academic_pressure_level": ("سطح فشار تحصیلی", "مقدار عددی مطابق مقیاس مجموعه‌داده.", "سبک زندگی", "امتیاز"),
    "job_satisfaction_score": ("امتیاز رضایت شغلی", "مقدار عددی مطابق مقیاس مجموعه‌داده.", "سبک زندگی", "امتیاز"),
    "financial_stress_level": ("سطح فشار مالی", "مقدار عددی مطابق مقیاس مجموعه‌داده.", "سبک زندگی", "امتیاز"),
    "working_hours_per_week": ("ساعت کاری هفتگی", "مجموع ساعت کار در هفته.", "سبک زندگی", "ساعت در هفته"),
    "anxiety_score": ("امتیاز اضطراب", "مقدار ثبت‌شده در مقیاس عددی مجموعه‌داده؛ ابزار تشخیص پزشکی نیست.", "شاخص‌های خوداظهاری", "امتیاز"),
    "depression_score": ("امتیاز افسردگی", "مقدار ثبت‌شده در مقیاس عددی مجموعه‌داده؛ ابزار تشخیص پزشکی نیست.", "شاخص‌های خوداظهاری", "امتیاز"),
    "stress_level": ("سطح استرس", "مقدار عددی مطابق مقیاس مجموعه‌داده.", "شاخص‌های خوداظهاری", "امتیاز"),
    "mood_swings_frequency": ("فراوانی نوسان خلق", "مقدار عددی مطابق مقیاس مجموعه‌داده.", "شاخص‌های خوداظهاری", "امتیاز"),
    "concentration_difficulty_level": ("سطح دشواری تمرکز", "مقدار عددی مطابق مقیاس مجموعه‌داده.", "شاخص‌های خوداظهاری", "امتیاز"),
    "panic_attack_history": ("سابقه حمله پانیک در داده", "گزینه بله یا خیر را انتخاب کنید.", "سوابق", None),
    "family_history_mental_illness": ("سابقه خانوادگی مشکلات سلامت روان", "گزینه بله یا خیر را انتخاب کنید.", "سوابق", None),
    "previous_mental_health_diagnosis": ("سابقه تشخیص قبلی", "گزینه بله یا خیر را انتخاب کنید.", "سوابق", None),
    "therapy_history": ("سابقه دریافت خدمات درمانی", "گزینه بله یا خیر را انتخاب کنید.", "سوابق", None),
    "substance_use": ("مصرف مواد در داده", "گزینه بله یا خیر را مطابق تعریف مجموعه‌داده انتخاب کنید.", "سوابق", None),
}

VALUE_LABELS = {
    "gender": {"Male": "مرد", "Female": "زن", "Other": "سایر"},
    "marital_status": {"Single": "مجرد", "Married": "متأهل", "Divorced": "مطلقه"},
    "education_level": {"High School": "دبیرستان", "Bachelor": "کارشناسی", "Master": "کارشناسی ارشد", "PhD": "دکتری"},
    "employment_status": {"Employed": "شاغل", "Self-Employed": "خویش‌فرما", "Unemployed": "بیکار", "Student": "دانشجو"},
}
BINARY_COLUMNS = {
    "panic_attack_history",
    "family_history_mental_illness",
    "previous_mental_health_diagnosis",
    "therapy_history",
    "substance_use",
}


@lru_cache(maxsize=1)
def get_dataset() -> pd.DataFrame:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")
    return pd.read_csv(DATASET_PATH)


@lru_cache(maxsize=1)
def get_feature_names() -> list[str]:
    return [c for c in get_dataset().columns if c != "mental_health_risk"]


@lru_cache(maxsize=1)
def get_questions() -> list[dict]:
    df = get_dataset()
    result = []
    for index, key in enumerate(get_feature_names(), start=1):
        series = df[key]
        label, help_text, section, unit = QUESTION_META.get(
            key, (key.replace("_", " ").title(), "مقدار را مطابق بازه مجموعه‌داده وارد کنید.", "سایر", None)
        )
        item = {
            "index": index,
            "key": key,
            "label": label,
            "help": help_text,
            "section": section,
            "unit": unit,
        }
        if series.dtype == "object":
            item["type"] = "select"
            values = series.dropna().drop_duplicates().tolist()
            item["choices"] = [
                {"value": str(value), "label": VALUE_LABELS.get(key, {}).get(str(value), str(value))}
                for value in values
            ]
        elif key in BINARY_COLUMNS:
            item["type"] = "select"
            item["choices"] = [
                {"value": "0", "label": "خیر"},
                {"value": "1", "label": "بله"},
            ]
        else:
            minimum = float(series.min())
            maximum = float(series.max())
            integer = pd.api.types.is_integer_dtype(series)
            item.update({
                "type": "number",
                "min": int(minimum) if integer else minimum,
                "max": int(maximum) if integer else maximum,
                "step": 1 if integer else 0.1,
                "decimals": 0 if integer else 1,
            })
        result.append(item)
    return result
