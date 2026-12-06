<?php

use App\Http\Controllers\PredictionController;
use Illuminate\Support\Facades\Route;

Route::get('/', [PredictionController::class, 'home'])->name('home');
Route::get('/assessment', [PredictionController::class, 'assessment'])->name('assessment');
Route::post('/assessment', [PredictionController::class, 'predict'])->name('assessment.predict');
