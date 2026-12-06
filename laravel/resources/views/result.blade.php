@extends('layouts.app')

@section('title', 'نتیجه مدل')

@section('content')
@php
    $prediction = $result['prediction'];
    $code = (int) $prediction['code'];
    $classText = [
        0 => ['title' => 'برچسب ریسک پایین', 'text' => 'مدل، ورودی‌های این پرسشنامه را به کلاس Low Risk در مجموعه‌داده نزدیک‌تر دانسته است. این عنوان صرفاً نام یک گروه داده‌ای است و تضمین‌کننده وضعیت سلامت یا نبود مسئله نیست.'],
        1 => ['title' => 'برچسب ریسک متوسط', 'text' => 'بر اساس الگوهایی که مدل از داده‌های آموزشی یاد گرفته، خروجی این ورودی در کلاس Moderate Risk قرار گرفته است. این نتیجه تشخیص پزشکی یا ارزیابی قطعی وضعیت فرد نیست.'],
        2 => ['title' => 'برچسب ریسک بالا', 'text' => 'مدل، این ورودی را در کلاس High Risk مجموعه‌داده قرار داده است. این فقط یک پیش‌بینی الگوریتمی بر پایه داده‌های پروژه است؛ نتیجه را به‌عنوان تشخیص یا برچسب قطعی درباره خودت تلقی نکن.'],
    ];
    $theme = [0 => 'result-low', 1 => 'result-medium', 2 => 'result-high'][$code] ?? 'result-medium';
    $description = $classText[$code] ?? $classText[1];
@endphp
<section class="result-page">
    <div class="container result-container">
        <div class="result-topline"><a class="back-home" href="{{ route('home') }}">← صفحه اصلی</a><span class="result-tag"><i></i> MODEL COMPLETED</span></div>
        <div class="result-hero {{ $theme }}">
            <div class="result-copy">
                <span class="section-kicker">YOUR MODEL OUTPUT</span>
                <div class="result-check">✦</div>
                <h1>نتیجه تحلیل آماده است</h1>
                <p>مدل Soft Voting پاسخ‌های ثبت‌شده را با الگوهای یادگرفته‌شده از دیتاست مقایسه کرده است.</p>
                <div class="prediction-label"><small>کلاس پیش‌بینی‌شده</small><strong>{{ $prediction['localized_label'] }}</strong><span>{{ $prediction['label'] }}</span></div>
            </div>
            <div class="result-orbit" aria-hidden="true"><div class="orbit-ring orbit-ring-one"></div><div class="orbit-ring orbit-ring-two"></div><div class="orbit-core"><span>{{ $code + 1 }}</span><small>CLASS</small></div><i class="orbit-dot dot-a"></i><i class="orbit-dot dot-b"></i><i class="orbit-dot dot-c"></i></div>
        </div>

        <div class="results-grid">
            <section class="result-panel probability-panel">
                <div class="panel-heading"><div><span class="section-kicker">CLASS SCORES</span><h2>امتیاز خروجی هر کلاس</h2></div><span class="panel-icon">▥</span></div>
                <p class="panel-intro">امتیازهای زیر از خروجی <b>predict_proba</b> مدل Soft Voting گرفته شده‌اند و مجموع آن‌ها تقریباً ۱۰۰٪ است.</p>
                <div class="probability-list">
                    @foreach($result['probabilities'] as $item)
                        @php $percentage = max(0, min(100, (float) $item['probability'] * 100)); @endphp
                        <div class="probability-item {{ (int) $item['code'] === $code ? 'is-predicted' : '' }}">
                            <div class="probability-meta"><div><span class="probability-dot dot-class-{{ $item['code'] }}"></span><strong>{{ $item['localized_label'] }}</strong><small>{{ $item['label'] }}</small></div><b>{{ number_format($percentage, 1) }}%</b></div>
                            <div class="probability-track"><span class="probability-fill fill-class-{{ $item['code'] }}" style="width: {{ $percentage }}%"></span></div>
                            @if((int) $item['code'] === $code)<em>کلاس انتخاب‌شده مدل</em>@endif
                        </div>
                    @endforeach
                </div>
                <div class="chart-footnote">این درصدها احتمال بالینی یا میزان اطمینان معتبر پزشکی نیستند؛ فقط امتیازهای احتمالاتی مدل‌اند.</div>
            </section>

            <section class="result-panel interpretation-panel">
                <div class="panel-heading"><div><span class="section-kicker">INTERPRETATION</span><h2>تفسیر برچسب</h2></div><span class="panel-icon panel-icon-star">✧</span></div>
                <div class="interpretation-badge {{ $theme }}">{{ $description['title'] }}</div>
                <p class="interpretation-text">{{ $description['text'] }}</p>
                <div class="interpretation-divider"></div>
                <h3>مدل چطور به این خروجی رسید؟</h3>
                <p class="small-explain">پیش‌بینی با ترکیب سه الگوریتم انجام شده است. وزن تصمیم درختی ۲، جنگل تصادفی ۲ و رگرسیون لجستیک ۱ در نظر گرفته شده است.</p>
                <div class="model-pills"><span>Decision Tree <b>×۲</b></span><span>Random Forest <b>×۲</b></span><span>Logistic Regression <b>×۱</b></span></div>
            </section>
        </div>

        @if(!empty($result['class_distribution']))
            <section class="result-panel distribution-panel">
                <div class="panel-heading"><div><span class="section-kicker">DATASET BASELINE</span><h2>فراوانی کلاس‌ها در کل دیتاست</h2></div><span class="panel-icon">▤</span></div>
                <p class="panel-intro">این نمودار نشان می‌دهد هر کلاس در ۲۵٬۰۰۰ ردیف دیتاست چند بار دیده شده است؛ این فراوانی کلی با امتیازهای شخصی مدل در نمودار بالا فرق دارد.</p>
                <div class="distribution-list">
                    @foreach($result['class_distribution'] as $item)
                        @php
                            $frequency = max(0, min(100, (float) $item['frequency'] * 100));
                            $isPredicted = (int) $item['code'] === $code;
                        @endphp
                        <div class="distribution-item {{ $isPredicted ? 'is-predicted' : '' }}">
                            <div class="distribution-meta"><strong>{{ $item['localized_label'] }}</strong><span>{{ number_format($item['count']) }} نمونه · {{ number_format($frequency, 2) }}٪</span></div>
                            <div class="distribution-track"><span class="distribution-fill fill-class-{{ $item['code'] }}" style="width: {{ $frequency }}%"></span></div>
                            @if($isPredicted)<small class="distribution-marker">کلاس پیش‌بینی‌شده برای این پاسخ‌ها</small>@endif
                        </div>
                    @endforeach
                </div>
                <p class="distribution-note">فراوانی کلاس‌ها فقط ترکیب دیتاست آموزشی را توصیف می‌کند؛ به‌تنهایی نشان نمی‌دهد وضعیت یک فرد در کدام کلاس قرار دارد.</p>
            </section>
        @endif

        <div class="result-disclaimer"><div class="notice-symbol">!</div><div><strong>محدودیت مهم این نتیجه</strong><p>{{ $result['disclaimer'] }} این پروژه روی برچسب‌های همین مجموعه‌داده آموزش دیده و جایگزین ارزیابی متخصص سلامت روان نیست. عملکرد بالای مدل روی این دیتاست به‌تنهایی اعتبار بالینی یا تعمیم‌پذیری به جمعیت واقعی را ثابت نمی‌کند.</p></div></div>

        <div class="result-actions"><a class="btn btn-primary btn-large" href="{{ route('assessment') }}">اجرای دوباره پرسشنامه <span class="btn-arrow">↻</span></a><a class="text-link" href="{{ route('home') }}">بازگشت به صفحه اصلی</a></div>
    </div>
</section>
@endsection
