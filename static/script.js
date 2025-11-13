let currentQuestion = 0;
let score = 0;
let answers = [];
let currentSubject = '';
let questions = [];

async function register() {
  const username = document.getElementById('username').value;
  const password = document.getElementById('password').value;
  const response = await fetch('http://localhost:5000/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });
  if (response.ok) {
    alert('Registration successful! Please login.');
    window.location.href = 'index.html'; // Redirect to login page
  } else {
    alert('Registration failed. Username may already exist.');
  }
}

async function login() {
  const username = document.getElementById('username').value;
  const password = document.getElementById('password').value;
  const response = await fetch('http://localhost:5000/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });
  if (response.ok) {
    const data = await response.json();
    localStorage.setItem('username', username);
    localStorage.setItem('user_id', data.user_id);
    window.location.href = 'dashboard.html'; // Redirect to dashboard
  } else {
    alert('Login failed. Invalid credentials.');
  }
}

async function startTask(subject) {
  currentSubject = subject;
  currentQuestion = 0; // Reset for new subject
  score = 0; // Reset for new task
  answers = [];
  const response = await fetch(`http://localhost:5000/paragraphs?subject=${subject}`);
  const data = await response.json();
  localStorage.setItem('paragraph', JSON.stringify(data));
  window.location.href = 'task.html';
}

async function loadTask() {
  const paragraph = JSON.parse(localStorage.getItem('paragraph'));
  document.getElementById('subject').textContent = currentSubject;
  document.getElementById('paragraph').textContent = paragraph.content;
  document.getElementById('ncert-link').href = paragraph.ncert_link;
  document.getElementById('ncert-link').textContent = paragraph.ncert_chapter;
  startReadTimer();
  const response = await fetch(`http://localhost:5000/questions?subject=${currentSubject}&score=${score}`);
  questions = await response.json();
  loadQuestion();
}

function startReadTimer() {
  let timeLeft = 300; // 5 minutes
  const timerDisplay = document.getElementById('read-timer');
  const interval = setInterval(() => {
    let minutes = Math.floor(timeLeft / 60);
    let seconds = timeLeft % 60;
    timerDisplay.textContent = `${minutes}:${seconds < 10 ? '0' : ''}${seconds}`;
    timeLeft--;
    if (timeLeft < 0) {
      clearInterval(interval);
      alert('Reading time over! Start quiz.');
    }
  }, 1000);
}

function startQuizTimer() {
  let timeLeft = 180; // 3 minutes per question
  const timerDisplay = document.getElementById('read-timer'); // Reuse for simplicity
  const interval = setInterval(() => {
    let minutes = Math.floor(timeLeft / 60);
    let seconds = timeLeft % 60;
    timerDisplay.textContent = `Quiz Time: ${minutes}:${seconds < 10 ? '0' : ''}${seconds}`;
    timeLeft--;
    if (timeLeft < 0) {
      clearInterval(interval);
      submitAnswer();
    }
  }, 1000);
}

function loadQuestion() {
  if (currentQuestion < 5) {
    document.getElementById('question').textContent = questions[currentQuestion].text;
    document.getElementById('opt1').textContent = questions[currentQuestion].option1;
    document.getElementById('opt2').textContent = questions[currentQuestion].option2;
    document.getElementById('opt3').textContent = questions[currentQuestion].option3;
    document.getElementById('opt4').textContent = questions[currentQuestion].option4;
    startQuizTimer();
  } else {
    window.location.href = 'dashboard.html'; // Return to dashboard after completing 5 questions
  }
}

async function submitAnswer() {
  const selected = document.querySelector('input[name="answer"]:checked');
  if (selected) {
    const userAnswer = questions[currentQuestion][`option${selected.value}`];
    const response = await fetch('http://localhost:5000/submit-answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: localStorage.getItem('user_id'), question_id: questions[currentQuestion].id, user_answer: userAnswer })
    });
    const result = await response.json();
    answers.push({ question: questions[currentQuestion].id, userAnswer, correct: result.correct });
    score += result.correct ? 4 : -1;
    currentQuestion++;
    localStorage.setItem('score', score);
    localStorage.setItem('answers', JSON.stringify(answers));
    loadQuestion();
  }
}

async function submitDoubt() {
  const doubt = document.getElementById('doubt-input').value;
  const response = await fetch('http://localhost:5000/doubt', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query: doubt })
  });
  document.getElementById('doubt-response').textContent = await response.json().answer;
}

async function loadDashboard() {
  document.getElementById('username').textContent = localStorage.getItem('username');
  const response = await fetch(`http://localhost:5000/results?user_id=${localStorage.getItem('user_id')}`);
  const data = await response.json();
  document.getElementById('progress-text').textContent = `${data.progress}/15 Questions Answered`;
  document.getElementById('progress-bar').style.width = `${(data.progress / 15) * 100}%`;
}

async function loadResults() {
  const response = await fetch(`http://localhost:5000/results?user_id=${localStorage.getItem('user_id')}`);
  const data = await response.json();
  document.getElementById('score').textContent = data.score;
  const subjectScores = data.subject_scores.reduce((acc, s) => {
    acc[s.subject] = s.correct * 4;
    return acc;
  }, { Physics: 0, Chemistry: 0, Biology: 0 });
  document.getElementById('physics-score').textContent = `${subjectScores.Physics}/20`;
  document.getElementById('chemistry-score').textContent = `${subjectScores.Chemistry}/20`;
  document.getElementById('biology-score').textContent = `${subjectScores.Biology}/20`;
  document.getElementById('weak-topics').textContent = data.score < 30 ? 'Revise: ' + Object.keys(subjectScores).filter(s => subjectScores[s] < 10).join(', ') : 'None';

  const ctx = document.getElementById('performance-chart').getContext('2d');
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Physics', 'Chemistry', 'Biology'],
      datasets: [{
        label: 'Score',
        data: [subjectScores.Physics, subjectScores.Chemistry, subjectScores.Biology],
        backgroundColor: ['#3b82f6', '#10b981', '#ef4444']
      }]
    },
    options: {
      scales: { y: { beginAtZero: true, max: 20 } },
      plugins: { title: { display: true, text: 'Quiz Performance' } }
    }
  });
}

if (document.getElementById('progress-text')) loadDashboard();
if (document.getElementById('task')) loadTask();
if (document.getElementById('score')) loadResults();