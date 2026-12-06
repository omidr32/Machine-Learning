<?php

use Illuminate\Support\Facades\Artisan;

Artisan::command('about:project', function () {
    $this->comment('MentalHealthPrediction — Laravel + FastAPI Soft Voting demo');
})->purpose('Show a short project description');
