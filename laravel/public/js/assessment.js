(() => {
    'use strict';

    const form = document.getElementById('assessmentForm');
    if (!form) return;

    const steps = Array.from(form.querySelectorAll('.question-step'));
    const previousButton = document.getElementById('prevButton');
    const nextButton = document.getElementById('nextButton');
    const finishButton = document.getElementById('finishButton');
    const progressFill = document.getElementById('progressFill');
    const currentNumber = document.getElementById('currentNumber');
    const totalNumber = document.getElementById('totalNumber');
    const sectionNumber = document.getElementById('sectionNumber');
    const sectionName = document.getElementById('sectionName');
    const answersField = document.getElementById('answersJson');

    let current = 0;
    const sections = [...new Set(steps.map((step) => step.dataset.section))];
    totalNumber.textContent = String(steps.length).toLocaleString('fa-IR');

    function currentInput() {
        return steps[current].querySelector('.answer-input');
    }

    function isCurrentValid() {
        const input = currentInput();
        if (!input || input.value.trim() === '') return false;
        return input.checkValidity();
    }

    function render() {
        steps.forEach((step, index) => {
            const active = index === current;
            step.classList.toggle('is-active', active);
            step.setAttribute('aria-hidden', active ? 'false' : 'true');
        });

        const step = steps[current];
        const sectionIndex = sections.indexOf(step.dataset.section);
        currentNumber.textContent = (current + 1).toLocaleString('fa-IR');
        sectionNumber.textContent = String(sectionIndex + 1).padStart(2, '0');
        sectionName.textContent = step.dataset.section;
        progressFill.style.width = `${((current + 1) / steps.length) * 100}%`;

        previousButton.disabled = current === 0;
        const last = current === steps.length - 1;
        nextButton.hidden = last;
        finishButton.hidden = !last;
        nextButton.disabled = !isCurrentValid();
        finishButton.disabled = !isCurrentValid();

        const input = currentInput();
        if (input) {
            window.setTimeout(() => input.focus({ preventScroll: true }), 30);
        }
    }

    function restoreAnswers() {
        const raw = window.assessmentRestore;
        if (!raw) return;
        try {
            const saved = typeof raw === 'string' ? JSON.parse(raw) : raw;
            if (!saved || typeof saved !== 'object') return;
            steps.forEach((step) => {
                const input = step.querySelector('.answer-input');
                const key = step.dataset.key;
                if (Object.prototype.hasOwnProperty.call(saved, key)) {
                    input.value = String(saved[key]);
                }
            });
        } catch (error) {
            // Ignore malformed old input; the user can safely re-enter answers.
        }
    }

    function collectAnswers() {
        const answers = {};
        for (const step of steps) {
            const input = step.querySelector('.answer-input');
            if (!input || input.value.trim() === '' || !input.checkValidity()) {
                return null;
            }
            const key = step.dataset.key;
            answers[key] = input.tagName === 'SELECT' ? input.value : Number(input.value);
        }
        return answers;
    }

    steps.forEach((step) => {
        const input = step.querySelector('.answer-input');
        input.addEventListener('input', () => {
            if (steps[current] === step) render();
        });
        input.addEventListener('change', () => {
            if (steps[current] === step) render();
        });
    });

    previousButton.addEventListener('click', () => {
        if (current > 0) {
            current -= 1;
            render();
        }
    });

    nextButton.addEventListener('click', () => {
        const input = currentInput();
        if (!isCurrentValid()) {
            input?.reportValidity();
            return;
        }
        if (current < steps.length - 1) {
            current += 1;
            render();
        }
    });

    form.addEventListener('submit', (event) => {
        const answers = collectAnswers();
        if (!answers) {
            event.preventDefault();
            const firstInvalid = steps.find((step) => {
                const input = step.querySelector('.answer-input');
                return !input.value.trim() || !input.checkValidity();
            });
            if (firstInvalid) {
                current = steps.indexOf(firstInvalid);
                render();
                firstInvalid.querySelector('.answer-input')?.reportValidity();
            }
            return;
        }
        answersField.value = JSON.stringify(answers);
        finishButton.disabled = true;
        finishButton.innerHTML = '<span class="mini-spinner"></span> در حال محاسبه…';
    });

    restoreAnswers();
    render();
})();
