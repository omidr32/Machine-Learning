@extends('layouts.app')

@section('title', 'پرسشنامه')

@section('content')
<section class="quiz-page">
    <div class="container quiz-shell">
        <div class="quiz-heading">
            <a class="back-home" href="{{ route('home') }}">← بازگشت به معرفی</a>
            <span class="section-kicker">INTERACTIVE ASSESSMENT</span>
            <h1>پرسشنامه ورودی مدل</h1>
            <p>هر سؤال را با توجه به تجربه یا اطلاعاتی که مایل به واردکردنش هستی پاسخ بده. متن راهنما برای روشن‌شدن منظور هر سؤال اضافه شده </p>
            <div class="quiz-privacy-note"><strong>یادآوری:</strong> این یک نمونه دانشگاهی برای نمایش عملکرد مدل روی یک دیتاست است، نه آزمون تشخیصی یا ابزار درمانی. لازم نیست اطلاعات شخصی واقعی وارد کنی؛ می‌توانی از پاسخ‌های فرضی هم استفاده کنی.</div>
        </div>

        @if($errors->any())
            <div class="form-alert" role="alert">{{ $errors->first() }}</div>
        @endif

        <form id="assessmentForm" method="POST" action="{{ route('assessment.predict') }}" novalidate>
            @csrf
            <input type="hidden" name="answers_json" id="answersJson" value="">
            <div class="quiz-card">
                <div class="quiz-card-top">
                    <div class="quiz-section-title"><span class="section-number" id="sectionNumber">01</span><div><small>بخش پرسشنامه</small><strong id="sectionName">مشخصات فردی</strong></div></div>
                    <div class="question-counter"><strong id="currentNumber">۱</strong><span>از</span><span id="totalNumber">۲۴</span></div>
                </div>
                <div class="progress-track"><div class="progress-fill" id="progressFill"></div></div>

                <div class="questions-area">
                    @foreach($questions as $index => $question)
                        <section class="question-step {{ $index === 0 ? 'is-active' : '' }}" data-step="{{ $index }}" data-key="{{ $question['key'] }}" data-section="{{ $question['section'] }}" aria-hidden="{{ $index === 0 ? 'false' : 'true' }}">
                            <div class="question-index">QUESTION {{ str_pad((string) $question['index'], 2, '0', STR_PAD_LEFT) }} <span>•</span> {{ $question['section'] }}</div>
                            <h2>{{ $question['label'] }}</h2>
                            <p class="question-help">{{ $question['help'] }}</p>
                            @if($question['type'] === 'select')
                                <div class="select-wrap">
                                    <select class="answer-input" id="answer-{{ $question['key'] }}" data-key="{{ $question['key'] }}" required>
                                        <option value="">یک گزینه را انتخاب کن</option>
                                        @foreach($question['choices'] as $choice)
                                            <option value="{{ $choice['value'] }}">{{ $choice['label'] }}</option>
                                        @endforeach
                                    </select>
                                    <span class="select-chevron">⌄</span>
                                </div>
                                <div class="input-foot"><span>گزینه‌های مجاز دیتاست</span><span>{{ count($question['choices']) }} گزینه</span></div>
                            @else
                                <div class="number-field-wrap">
                                    <input class="answer-input numeric-input" type="number" id="answer-{{ $question['key'] }}" data-key="{{ $question['key'] }}" min="{{ $question['min'] }}" max="{{ $question['max'] }}" step="{{ $question['step'] }}" inputmode="{{ $question['decimals'] === 0 ? 'numeric' : 'decimal' }}" placeholder="مقدار را وارد کن" required>
                                    @if(!empty($question['unit'])) <span class="unit-chip">{{ $question['unit'] }}</span> @endif
                                </div>
                                <div class="input-foot"><span>بازه مجاز: {{ $question['min'] }} تا {{ $question['max'] }}</span><span>گام: {{ $question['step'] }}</span></div>
                            @endif
                        </section>
                    @endforeach
                </div>

                <div class="quiz-card-bottom">
                    <button class="btn btn-ghost" type="button" id="prevButton" disabled><span>→</span> قبلی</button>
                    <div class="keyboard-hint">برای ادامه، پاسخ این سؤال را کامل کن</div>
                    <button class="btn btn-primary" type="button" id="nextButton" disabled>سؤال بعدی <span class="btn-arrow">←</span></button>
                    <button class="btn btn-finish" type="submit" id="finishButton" hidden>محاسبه نتیجه <span class="btn-arrow">✦</span></button>
                </div>
            </div>
        </form>

        <div class="quiz-footnote"><span class="footnote-icon">i</span><p>این نسخه فقط برای سنین ۱۸ تا ۶۰ سال (بازه سنی موجود در دیتاست) تنظیم شده است. پاسخ‌ها در پایگاه داده ذخیره نمی‌شوند؛ فقط برای اجرای پیش‌بینی به سرویس محلی FastAPI ارسال می‌شوند. خروجی مدل، تشخیص پزشکی یا ارزیابی قطعی سلامت روان نیست.</p></div>
    </div>
</section>
@endsection

@push('scripts')
<script>
    window.assessmentRestore = '';
</script>
<script src="{{ asset('js/assessment.js') }}" defer></script>
@endpush
