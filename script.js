// script.js - Handles loan form submission and sends data to the backend which forwards it to Telegram

document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('loan-form');
  const resultDiv = document.getElementById('result');
  const monthlyPayEl = document.getElementById('monthly-pay');
  const totalPayEl = document.getElementById('total-pay');

  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const amount = form.amount.value;
    const rate = form.rate.value;
    const term = form.term.value;

    // Simple client‑side calculation (mirrors backend)
    const principal = parseFloat(amount);
    const monthlyRate = parseFloat(rate) / 100 / 12;
    const n = parseInt(term, 10);
    let monthlyPayment;
    if (monthlyRate === 0) {
      monthlyPayment = (principal / n).toFixed(2);
    } else {
      const payment = principal * monthlyRate * Math.pow(1 + monthlyRate, n) / (Math.pow(1 + monthlyRate, n) - 1);
      monthlyPayment = payment.toFixed(2);
    }
    const totalPayment = (monthlyPayment * n).toFixed(2);

    monthlyPayEl.textContent = `$${monthlyPayment}`;
    totalPayEl.textContent = `$${totalPayment}`;
    resultDiv.classList.remove('hidden');


  });
});
