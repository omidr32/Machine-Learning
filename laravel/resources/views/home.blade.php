@extends('layouts.app')

@section('title', 'خانه')

@section('content')
<section class="hero-section">
    <div class="hero-orb orb-one"></div><div class="hero-orb orb-two"></div>
    <div class="container hero-grid">
        <div class="hero-copy">
            <div class="eyebrow"><span class="eyebrow-dot"></span> MACHINE LEARNING · SOFT VOTING</div>
            <h1>احتمال ابتلا به بیماری روانی<br><span>بر اساس پیش بینی مدل آموزش دیده</span></h1>
            <p class="hero-lead">یک تجربه تعاملی برای نمایش عملکرد مدل یادگیری ماشین روی مجموعه‌داده سلامت روان. به چند سؤال مبتنی بر ستون‌های دیتاست پاسخ بده و خروجی مدل را همراه با نمودار مشاهده کن.</p>
            <div class="hero-actions">
                <a class="btn btn-primary btn-large" href="{{ route('assessment') }}">شروع پرسشنامه <span class="btn-arrow">←</span></a>
                <a class="text-link" href="#method">آشنایی با روش مدل <span>↓</span></a>
            </div>
            <div class="hero-note"><span class="note-icon">i</span><span>ویژه افراد ۱۸ تا ۶۰ سال؛ بر اساس بازه سنی دیتاست</span></div>
        </div>
        <div class="hero-art" aria-label="نمای شماتیک تحلیل داده">
            <div class="art-glow"></div>
            <div class="floating-tag tag-top"><span class="tag-dot green"></span> Soft Voting</div>
            <div class="dashboard-card">
                <div class="dash-top"><div><span class="dash-kicker">MODEL OUTPUT</span><strong>تحلیل الگوها</strong></div><div class="dash-icon">✳</div></div>
                <div class="dash-score"><div class="score-ring"><div class="ring-inner"><span>۳</span><small>کلاس</small></div></div><div><strong>طبقه‌بندی چندکلاسه</strong><small>سه مدل در یک تصمیم ترکیب می‌شوند</small></div></div>
                <div class="dash-bars">
                    <div class="dash-bar-row"><span>Decision Tree</span><i><b style="width:84%"></b></i><em>2×</em></div>
                    <div class="dash-bar-row"><span>Random Forest</span><i><b style="width:84%"></b></i><em>2×</em></div>
                    <div class="dash-bar-row"><span>Logistic Regression</span><i><b style="width:42%"></b></i><em>1×</em></div>
                </div>
                <div class="dash-foot"><span class="pulse-dot"></span> مدل آماده دریافت ورودی</div>
            </div>
            <div class="floating-tag tag-bottom"><span class="tiny-spark">✦</span> تحلیل مبتنی بر داده</div>
            <div class="art-shape shape-a"></div><div class="art-shape shape-b"></div>
        </div>
    </div>
</section>

<section class="stats-strip">
    <div class="container stats-grid">
        <div class="stat-item"><strong>25,000</strong><span>ردیف در مجموعه‌داده</span></div>
        <div class="stat-item"><strong>24</strong><span>ویژگی ورودی</span></div>
        <div class="stat-item"><strong>3</strong><span>کلاس خروجی</span></div>
        <div class="stat-item"><strong>2·2·1</strong><span>وزن‌های Soft Voting</span></div>
    </div>
</section>

<section class="section-block" id="about">
    <div class="container">
        <div class="section-heading"><span class="section-kicker">HOW IT WORKS</span><h2>از پاسخ‌ها تا خروجی مدل</h2><p>فرایند ساده است: پاسخ‌ها به ترتیب دریافت می‌شوند، ساختار ورودی با ویژگی‌های فایل CSV تطبیق داده می‌شود و سپس به مدل آموزش‌دیده می‌رسند.</p></div>
        <div class="steps-grid">
            <article class="info-card"><div class="card-number n-green">۰۱</div><div class="card-icon icon-green">☷</div><h3>پاسخ به پرسش‌ها</h3><p>۲۴ ویژگی به ترتیب ستون‌های فایل CSV نمایش داده می‌شوند؛ از گزینه‌های دسته‌ای تا بازه‌های عددی.</p></article>
            <article class="info-card"><div class="card-number n-teal">۰۲</div><div class="card-icon icon-teal">⌘</div><h3>پردازش و پیش‌بینی</h3><p>Laravel پاسخ‌ها را به FastAPI می‌فرستد و سرویس، همان Pipeline مدل Soft Voting را اجرا می‌کند.</p></article>
            <article class="info-card"><div class="card-number n-amber">۰۳</div><div class="card-icon icon-amber">▥</div><h3>نمایش نتیجه</h3><p>کلاس پیش‌بینی‌شده و امتیاز خروجی هر سه کلاس در قالب نمودار و توضیح نمایش داده می‌شود.</p></article>
        </div>
    </div>
</section>

<section class="method-section" id="method">
    <div class="container method-grid">
        <div><span class="section-kicker light-kicker">THE ENSEMBLE</span><h2>سه الگوریتم،<br>یک تصمیم ترکیبی</h2><p>در Soft Voting احتمال‌های خروجی سه طبقه‌بند با وزن‌های انتخاب‌شده ترکیب می‌شوند. وزن‌های استفاده‌شده در پروژه، مطابق پیاده‌سازی موجود، ۲، ۲ و ۱ هستند.</p><a class="btn btn-light" href="{{ route('assessment') }}">امتحان مدل <span class="btn-arrow">←</span></a></div>
        <div class="method-stack">
            <div class="method-row"><span class="method-symbol symbol-leaf">T</span><div><strong>Decision Tree</strong><small>درخت تصمیم · وزن ۲</small></div><b class="weight-pill">× ۲</b></div>
            <div class="method-row"><span class="method-symbol symbol-wave">R</span><div><strong>Random Forest</strong><small>جنگل تصادفی · وزن ۲</small></div><b class="weight-pill">× ۲</b></div>
            <div class="method-row"><span class="method-symbol symbol-sun">L</span><div><strong>Logistic Regression</strong><small>رگرسیون لجستیک · وزن ۱</small></div><b class="weight-pill">× ۱</b></div>
            <div class="method-total"><span>ترکیب وزن‌ها</span><strong>2 + 2 + 1</strong></div>
        </div>
    </div>
</section>

<section class="notice-section">
    <div class="container notice-card"><div class="notice-symbol">!</div><div><strong>نکته مهم درباره نتیجه</strong><p>این سامانه یک پروژه دانشگاهی برای نمایش طبقه‌بندی برچسب‌های یک دیتاست است؛ ابزار تشخیص، غربالگری یا توصیه درمانی نیست. نام کلاس‌های «ریسک پایین، متوسط و بالا» فقط همان برچسب‌های موجود در داده‌اند و نباید به‌عنوان نتیجه قطعی درباره سلامت یک فرد تفسیر شوند.</p></div></div>
</section>
@endsection
