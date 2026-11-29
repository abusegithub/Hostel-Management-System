document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('form[data-confirm]').forEach(form => {
        form.addEventListener('submit', event => {
            if (!window.confirm(form.dataset.confirm)) event.preventDefault();
        });
    });

    document.querySelectorAll('.phone-field').forEach(input => {
        input.addEventListener('input', () => {
            input.value = input.value.replace(/\D/g, '').slice(0, 10);
        });
    });

    document.querySelectorAll('.password-field').forEach(input => {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'password-toggle';
        button.textContent = 'Show';
        input.insertAdjacentElement('afterend', button);
        button.addEventListener('click', () => {
            const visible = input.type === 'text';
            input.type = visible ? 'password' : 'text';
            button.textContent = visible ? 'Show' : 'Hide';
        });
    });
});

document.addEventListener('DOMContentLoaded', () => {
    const course = document.querySelector('select[name=course]');
    const year = document.querySelector('#academic-year');
    if (!course || !year) return;
    const refreshYears = () => {
        const max = course.value === 'GNM' ? 3 : 4;
        const selected = Number(year.value || 1);
        year.replaceChildren();
        for (let n = 1; n <= max; n += 1) {
            const option = document.createElement('option');
            option.value = String(n);
            option.textContent = `Year ${n}`;
            year.append(option);
        }
        year.value = String(Math.min(selected, max));
    };
    course.addEventListener('change', refreshYears);
    refreshYears();
});
