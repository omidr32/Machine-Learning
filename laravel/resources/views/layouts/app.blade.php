<!doctype html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="theme-color" content="#087a55">
    <meta name="description" content="دموی دانشگاهی طبقه‌بندی برچسب‌های مجموعه‌داده با الگوریتم Soft Voting">
    <title>@yield('title', 'پیش‌بینی مبتنی بر داده') | Mental-Health</title>
    <link rel="stylesheet" href="{{ asset('css/app.css') }}">
    @stack('head')
</head>
<body>
    <header class="site-header">
        <div class="container header-inner">
            <a class="brand" href="{{ route('home') }}" aria-label="صفحه اصلی Mental-Health">
                <span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 32 32" fill="none"><path d="M25.8 5.2C16.3 5.1 8.4 8.1 6 15.1c-1.6 4.7 1.4 9.6 6.2 9.6 7.7 0 12.8-8.1 13.6-19.5Z" fill="currentColor" opacity=".18"/><path d="M7 25C10.7 17.1 15.9 12.5 24.7 7.1M12 18.5c.1-3.1-1.4-5.3-3.8-6.8m8.3 2.2c.2-2.7-.5-4.9-2.2-6.7" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></span>
                <span><strong>Mental-Health</strong><small>پروژه یادگیری ماشین</small></span>
            </a>
            <nav class="header-nav">
                <a href="{{ route('home') }}#about">درباره پروژه</a>
                <a href="{{ route('home') }}#method">روش مدل</a>
                <a class="nav-cta" href="{{ route('assessment') }}">شروع آزمون <span aria-hidden="true">←</span></a>
            </nav>
        </div>
    </header>

    <main>
        @yield('content')
    </main>

    <footer class="site-footer">
        <div class="container footer-inner">
            <div class="footer-brand"><span class="brand-dot"></span> Mental-Health <span class="footer-sep">•</span> دموی دانشگاهی</div>
            <p>خروجی این سامانه فقط پیش‌بینی برچسب‌های دیتاست است و کاربرد تشخیصی یا درمانی ندارد.</p>
        </div>
    </footer>
    <script src="{{ asset('js/app.js') }}" defer></script>
    @stack('scripts')
</body>
</html>
