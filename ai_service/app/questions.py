from functools import lru_cache

import pandas as pd

from .config import DATASET_PATH

# User-facing labels and explanatory notes. The original CSV column names and
# values are preserved when answers are sent to the model.
QUESTION_META = {
    "age": ("سن", "سن خود را بر حسب سال وارد کن. این پرسش فقط برای هماهنگی با بازه سنی موجود در دیتاست است.", "مشخصات فردی", "سال"),
    "gender": ("جنسیت", "گزینه‌ای را انتخاب کن که در داده‌های این پروژه با تو مطابقت دارد.", "مشخصات فردی", None),
    "marital_status": ("وضعیت تأهل", "وضعیت فعلی خود را از بین گزینه‌های موجود انتخاب کن.", "مشخصات فردی", None),
    "education_level": ("آخرین مقطع تحصیلی", "بالاترین مقطع تحصیلی تکمیل‌شده را انتخاب کن.", "مشخصات فردی", None),
    "employment_status": ("وضعیت اشتغال", "وضعیت فعلی تحصیل یا اشتغال خود را نزدیک‌ترین گزینه انتخاب کن.", "مشخصات فردی", None),
    "sleep_hours": ("مدت خواب روزانه", "به طور میانگین در هر شبانه‌روز چند ساعت می‌خوابی؟ عدد تقریبی را وارد کن.", "سبک زندگی", "ساعت در روز"),
    "physical_activity_hours_per_week": ("فعالیت بدنی در هفته", "در یک هفته معمولی، مجموعاً چند ساعت پیاده‌روی، ورزش یا فعالیت بدنی داری؟", "سبک زندگی", "ساعت در هفته"),
    "screen_time_hours_per_day": ("زمان استفاده از صفحه‌نمایش", "در یک روز معمولی، مجموع استفاده‌ات از موبایل، رایانه، تلویزیون و تبلت چند ساعت است؟", "سبک زندگی", "ساعت در روز"),
    "social_support_score": ("میزان حمایت اطرافیان", "از ۱ تا ۱۰، چقدر احساس می‌کنی خانواده یا دوستان در زمان نیاز از تو حمایت می‌کنند؟ ۱ یعنی بسیار کم و ۱۰ یعنی بسیار زیاد.", "سبک زندگی", "امتیاز از ۱ تا ۱۰"),
    "work_stress_level": ("فشار روانی کار", "اگر شاغلی، فشار و تنش کاری معمولت را از ۱ تا ۱۰ مشخص کن؛ ۱ یعنی بسیار کم و ۱۰ یعنی بسیار زیاد. اگر شاغل نیستی، مطابق گزینه‌های قابل‌اعمال دیتاست پاسخ بده.", "سبک زندگی", "امتیاز از ۱ تا ۱۰"),
    "academic_pressure_level": ("فشار تحصیلی", "میزان فشاری را که به خاطر درس، امتحان یا تکالیف احساس می‌کنی از ۱ تا ۱۰ مشخص کن؛ ۱ یعنی بسیار کم و ۱۰ یعنی بسیار زیاد.", "سبک زندگی", "امتیاز از ۱ تا ۱۰"),
    "job_satisfaction_score": ("رضایت از کار", "اگر شاغلی، رضایت کلی‌ات از کار فعلی را از ۱ تا ۱۰ مشخص کن؛ ۱ یعنی اصلاً راضی نیستم و ۱۰ یعنی کاملاً راضی‌ام.", "سبک زندگی", "امتیاز از ۱ تا ۱۰"),
    "financial_stress_level": ("فشار مالی", "در حال حاضر نگرانی یا فشاری که مسائل مالی برایت ایجاد می‌کنند چقدر است؟ ۱ یعنی بسیار کم و ۱۰ یعنی بسیار زیاد.", "سبک زندگی", "امتیاز از ۱ تا ۱۰"),
    "working_hours_per_week": ("ساعت کار هفتگی", "در یک هفته معمولی چند ساعت کار می‌کنی؟ مجموع ساعت‌ها را وارد کن.", "سبک زندگی", "ساعت در هفته"),
    "anxiety_score": ("میزان احساس نگرانی و دلشوره", "در این پرسش پروژه‌ای، میزان تجربه نگرانی یا دلشوره را در مقیاس ۱ تا ۱۰ برآورد کن؛ ۱ یعنی بسیار کم و ۱۰ یعنی بسیار زیاد. این امتیاز ابزار تشخیص پزشکی نیست.", "احساسات و تمرکز", "امتیاز از ۱ تا ۱۰"),
    "depression_score": ("میزان افت خلق و بی‌انرژی بودن", "در مقیاس ۱ تا ۱۰، میزان تجربه حال‌وهوای پایین یا کم‌شدن انرژی را طبق برداشت کلی خودت مشخص کن؛ ۱ یعنی بسیار کم و ۱۰ یعنی بسیار زیاد. این سؤال تشخیص افسردگی نیست.", "احساسات و تمرکز", "امتیاز از ۱ تا ۱۰"),
    "stress_level": ("میزان استرس کلی", "در مجموع روزهای معمولت، فشار و تنش ذهنی را از ۱ تا ۱۰ چقدر ارزیابی می‌کنی؟ ۱ یعنی تقریباً بدون استرس و ۱۰ یعنی استرس بسیار زیاد.", "احساسات و تمرکز", "امتیاز از ۱ تا ۱۰"),
    "mood_swings_frequency": ("تغییرات خلق‌وخو", "در یک بازه معمول، چقدر پیش می‌آید که حالت روحی‌ات نسبت به قبل تغییر کند؟ ۱ یعنی به‌ندرت و ۱۰ یعنی بسیار زیاد.", "احساسات و تمرکز", "امتیاز از ۱ تا ۱۰"),
    "concentration_difficulty_level": ("دشواری تمرکز", "هنگام درس، کار یا انجام یک کار معمولی، تمرکزکردن برایت چقدر دشوار است؟ ۱ یعنی اصلاً دشوار نیست و ۱۰ یعنی بسیار دشوار است.", "احساسات و تمرکز", "امتیاز از ۱ تا ۱۰"),
    "panic_attack_history": ("تجربه حمله پانیک", "آیا تا به حال تجربه‌ای داشته‌ای که در آن ناگهان ترس یا اضطراب بسیار شدیدی را تجربه کنی؟ پاسخ را فقط مطابق تعریف این فیلد در دیتاست انتخاب کن.", "سوابق و تجربه‌ها", None),
    "family_history_mental_illness": ("سابقه خانوادگی مشکلات سلامت روان", "آیا در خانواده نزدیکت سابقه‌ای از مشکلات سلامت روان وجود داشته است؟ اگر نمی‌دانی، برای این نسخه نزدیک‌ترین پاسخ موجود را انتخاب کن.", "سوابق و تجربه‌ها", None),
    "previous_mental_health_diagnosis": ("سابقه دریافت تشخیص تخصصی", "آیا پیش‌تر از یک متخصص سلامت روان تشخیص حرفه‌ای دریافت کرده‌ای؟ این پرسش صرفاً یکی از فیلدهای دیتاست است.", "سوابق و تجربه‌ها", None),
    "therapy_history": ("سابقه مراجعه برای دریافت کمک تخصصی", "آیا تا به حال برای مسائل مربوط به سلامت روان از روان‌شناس، روان‌پزشک یا خدمات مشاوره کمک گرفته‌ای؟", "سوابق و تجربه‌ها", None),
    "substance_use": ("سابقه مصرف مواد در تعریف دیتاست", "این فیلد در دیتاست به سابقه مصرف اشاره دارد. فقط در صورت تمایل و مطابق تعریف داده پاسخ بده؛ این اطلاعات برای تشخیص یا قضاوت درباره فرد استفاده نمی‌شود.", "سوابق و تجربه‌ها", None),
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
