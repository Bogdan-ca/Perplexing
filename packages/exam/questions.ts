// The demo exam's questions and grading (shared by the Node server and the Cloudflare Worker).
export const QUESTIONS = [
  { id: 'q1', text: 'Ce senzor al brățării simte vibrația mușchiului?', options: ['Piezo', 'Senzorul de puls', 'Accelerometrul', 'Bluetooth-ul'], answer: 0 },
  { id: 'q2', text: 'Ce dovedește PERPLEX la fiecare click?', options: ['Cine ești din buletin', 'Că inputul a venit dintr-un mușchi viu', 'Ce gândești', 'Că ai internet bun'], answer: 1 },
  { id: 'q3', text: 'Ce se scrie pe blockchain?', options: ['Semnalele brute ale mușchilor', 'Tastele apăsate', 'Rădăcina Merkle a paginilor semnate', 'Parola ta'], answer: 2 },
  { id: 'q4', text: 'Cât face 7 × 8?', options: ['54', '56', '58', '64'], answer: 1 },
  { id: 'q5', text: 'Scrie o propoziție despre ce te face om:', free: true },
] as { id: string; text: string; options?: string[]; answer?: number; free?: boolean }[];

/** The questions without their answers, for the student's page. */
export const publicQuestions = () => QUESTIONS.map(({ answer: _a, ...q }) => q);

/** Grade out of 10. */
export function grade(answers: any) {
  const correct = QUESTIONS.filter((q) => !q.free && Number(answers?.[q.id]) === q.answer).length;
  const wrote = String(answers?.q5 ?? '').trim().length >= 10 ? 1 : 0;
  return Math.round(((correct + wrote) / QUESTIONS.length) * 100) / 10;
}
