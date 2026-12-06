<?php

namespace App\Http\Controllers;

use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;
use Illuminate\View\View;
use Illuminate\Http\RedirectResponse;

class PredictionController extends Controller
{
    private function aiBaseUrl(): string
    {
        return rtrim((string) config('services.ai.url', 'http://127.0.0.1:8001'), '/');
    }

    public function home(): View
    {
        return view('home');
    }

    public function assessment(): View
    {
        try {
            $response = Http::acceptJson()
                ->connectTimeout(5)
                ->timeout(15)
                ->get($this->aiBaseUrl().'/api/questions');

            if ($response->failed()) {
                return view('unavailable', [
                    'message' => 'سرویس مدل پاسخ مناسبی برنگرداند. وضعیت سرویس FastAPI را بررسی کنید.',
                ]);
            }

            $questions = $response->json('questions', []);
            if (count($questions) !== 24) {
                return view('unavailable', [
                    'message' => 'ساختار سؤال‌های دریافتی با ۲۴ ویژگی مورد انتظار پروژه مطابقت ندارد.',
                ]);
            }

            return view('assessment', compact('questions'));
        } catch (ConnectionException) {
            return view('unavailable', [
                'message' => 'سرویس FastAPI در دسترس نیست. ابتدا سرویس هوش مصنوعی را اجرا کنید.',
            ]);
        }
    }

    public function predict(Request $request): View|RedirectResponse
    {
        $validated = $request->validate([
            'answers_json' => ['required', 'string', 'max:20000'],
        ]);

        $answers = json_decode($validated['answers_json'], true);
        if (!is_array($answers) || json_last_error() !== JSON_ERROR_NONE) {
            return back()->withErrors(['answers_json' => 'داده‌های فرم معتبر نیستند. لطفاً پاسخ‌ها را دوباره بررسی کنید.']);
        }

        try {
            $response = Http::acceptJson()
                ->asJson()
                ->connectTimeout(5)
                ->timeout(180)
                ->post($this->aiBaseUrl().'/api/predict', [
                    'answers' => $answers,
                ]);

            if ($response->failed()) {
                $detail = $response->json('detail');
                $message = is_string($detail)
                    ? $detail
                    : 'سرویس مدل نتوانست پاسخ‌ها را پردازش کند. لطفاً مقادیر فرم را بررسی کنید.';

                return back()->withErrors(['prediction' => $message]);
            }

            $result = $response->json();
            if (!isset($result['prediction'], $result['probabilities'])) {
                return back()->withErrors(['prediction' => 'ساختار پاسخ مدل معتبر نیست.']);
            }

            return view('result', [
                'result' => $result,
                'answers' => $answers,
            ]);
        } catch (ConnectionException) {
            return back()->withErrors([
                'prediction' => 'ارتباط با FastAPI برقرار نشد. پاسخ‌ها ذخیره نشده‌اند؛ سرویس را اجرا کنید و دوباره پاسخ‌ها را وارد کنید.',
            ]);
        }
    }
}
