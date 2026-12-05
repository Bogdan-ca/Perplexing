// The demo exam's questions and grading (shared by the Node server and the Cloudflare Worker).
// Short arithmetic on purpose: the point of the demo is the input behind each answer, typed (keys) or clicked.
type Question = { id: string; prompt: string; label?: string; kind: 'number' | 'choice'; options?: string[]; answer: string };

export const QUESTIONS: Question[] = [
  { id: 'q1', prompt: '2 + 2', kind: 'number', answer: '4' },
  { id: 'q2', prompt: '7 × 8', kind: 'choice', options: ['54', '56', '58', '64'], answer: '56' },
  { id: 'q3', prompt: '15 − 9', kind: 'number', answer: '6' },
  { id: 'q4', prompt: '3x = 12', label: 'Cât este x?', kind: 'number', answer: '4' },
  { id: 'q5', prompt: 'A = L × l', label: 'Aria unui dreptunghi cu L = 6 și l = 4', kind: 'choice', options: ['10', '20', '24', '28'], answer: '24' },
  { id: 'q6', prompt: '√81', kind: 'number', answer: '9' },
];

/** The questions without their answers, for the student's page. */
export const publicQuestions = () => QUESTIONS.map(({ answer: _a, ...q }) => q);

const norm = (v: unknown) => String(v ?? '').trim().replace(',', '.').replace(/^\+/, '');

/** Grade out of 10, one decimal. */
export function grade(answers: any) {
  const correct = QUESTIONS.filter((q) => norm(answers?.[q.id]) === q.answer).length;
  return Math.round((correct / QUESTIONS.length) * 100) / 10;
}
