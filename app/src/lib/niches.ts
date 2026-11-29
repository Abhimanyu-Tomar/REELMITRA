// Mirrors engine/niches/*.json (labels only; the engine holds the full playbooks).
export type NicheId =
  | 'food' | 'beauty' | 'fitness' | 'spirituality' | 'art' | 'pets' | 'travel' | 'other';

export const NICHES: { id: NicheId; label: string; emoji: string; blurb: string }[] = [
  { id: 'food', label: 'Food', emoji: '🍛', blurb: 'Recipes & street food' },
  { id: 'beauty', label: 'Beauty', emoji: '💄', blurb: 'Makeup, skin & hair' },
  { id: 'fitness', label: 'Fitness', emoji: '💪', blurb: 'Workouts & healthy meals' },
  { id: 'spirituality', label: 'Spirituality', emoji: '🕉️', blurb: 'Practices, stories, places' },
  { id: 'art', label: 'Art & craft', emoji: '🎨', blurb: 'From blank page to finished' },
  { id: 'pets', label: 'Pets', emoji: '🐶', blurb: 'Care, training, cute moments' },
  { id: 'travel', label: 'Travel', emoji: '🧳', blurb: 'Places, costs, itineraries' },
  { id: 'other', label: 'Something else', emoji: '✨', blurb: 'Tell the agent your topic' },
];

export const LANGUAGES = ['Hinglish', 'Hindi', 'English'] as const;
export type Language = (typeof LANGUAGES)[number];

export const PER_WEEK = [1, 3, 5] as const;

export type Format = 'own_clip' | 'photo_motion' | 'ai_video';
export const FORMATS: { id: Format; label: string; note: string }[] = [
  { id: 'own_clip', label: 'Edit my own clips', note: 'You film, the agent edits. Most trusted.' },
  { id: 'photo_motion', label: 'Photo-motion reels', note: 'Realistic AI photos with motion. Low cost.' },
  { id: 'ai_video', label: 'AI video reels', note: 'Full AI video. Premium credits.' },
];
