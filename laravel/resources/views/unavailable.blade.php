@extends('layouts.app')

@section('title', 'سرویس در دسترس نیست')

@section('content')
<section class="unavailable-page"><div class="container unavailable-card"><div class="unavailable-icon">↯</div><span class="section-kicker">SERVICE CONNECTION</span><h1>ارتباط با سرویس برقرار نشد</h1><p>{{ $message }}</p><div class="unavailable-actions"><a class="btn btn-primary" href="{{ route('home') }}">صفحه اصلی</a><a class="btn btn-ghost" href="{{ route('assessment') }}">تلاش دوباره</a></div><small>آدرس پیش‌فرض FastAPI: 127.0.0.1:8001</small></div></section>
@endsection
