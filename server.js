// server.js - Express backend to receive loan form data and send Telegram notification

require('dotenv').config();
const express = require('express');
const fetch = require('node-fetch');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json());
app.use(express.static(__dirname));

// Helper to calculate monthly payment (optional)
function calculateMonthlyPayment(amount, annualRate, termMonths) {
  const principal = parseFloat(amount);
  const monthlyRate = parseFloat(annualRate) / 100 / 12;
  const n = parseInt(termMonths, 10);
  if (monthlyRate === 0) return (principal / n).toFixed(2);
  const payment = principal * monthlyRate * Math.pow(1 + monthlyRate, n) / (Math.pow(1 + monthlyRate, n) - 1);
  return payment.toFixed(2);
}

app.post('/notify', async (req, res) => {
  const { amount, rate, term } = req.body;
  if (!amount || !rate || !term) {
    return res.status(400).json({ success: false, error: 'Missing fields' });
  }

  const monthlyPayment = calculateMonthlyPayment(amount, rate, term);
  const message = `🟢 *New Loan Request*\nAmount: $${amount}\nRate: ${rate}%\nTerm: ${term} months\nMonthly Payment: $${monthlyPayment}`;

  const token = process.env.TELEGRAM_BOT_TOKEN || 'YOUR_BOT_TOKEN_HERE';
  const chatId = process.env.TELEGRAM_CHAT_ID || 'YOUR_CHAT_ID_HERE';
  const url = `https://api.telegram.org/bot${token}/sendMessage`;

  try {
    const tgRes = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ chat_id: chatId, text: message, parse_mode: 'Markdown' })
    });
    const tgData = await tgRes.json();
    if (!tgData.ok) {
      console.error('Telegram API error:', tgData);
    }
    res.json({ success: true });
  } catch (err) {
    console.error('Error sending Telegram message:', err);
    res.status(500).json({ success: false, error: 'Failed to send Telegram message' });
  }
});

app.listen(PORT, () => {
  console.log(`Server listening on port ${PORT}`);
});
