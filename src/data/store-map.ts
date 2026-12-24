// The one map of product links from this site to the SALT Online Store.
// Both sites belong to Senior and Living Today Services LLC.
//
// Rules: link only to items that are on sale, only where the item fits the article, and make
// no health or safety promises. Leave legal, Medicare and hospital articles without products.
// Run `npm run build && npm run check:store` to find items the store has stopped selling.
import { storeLink } from './site';

export interface StorePick { name: string; note: string; path: string }

const ITEMS = {
  keySafe: { name: 'Wall-mounted combination key safe', note: 'Four-digit lock, with room for spare keys.', path: '/products/wall-mounted-key-lock-box-key-safe-box-weatherproof-4-digit-combination-key-storage-security-lock-box' },
  nightLight: { name: 'Motion-sensor night light', note: 'Rechargeable. Turns on in the dark when someone walks by.', path: '/products/motion-sensor-light-usb-rechargeable-night-light-led-lamp-for-kitchen-bedroom-stairs-hallway-cabinet-closet-wardrobe-nightlight' },
  reacher: { name: '32-inch reacher grabber', note: 'Picks up dropped items without all the bending.', path: '/products/grabber-tool-32-trash-picker-with-strong-magnetic-tip-deft-claw-reacher-grabber-for-elderly-360-rotating-foldablegripper-1' },
  shoeHorn: { name: 'Extendable shoe horn', note: 'A long handle for getting shoes on with less bending.', path: '/products/adjustable-long-handle-shoe-horn-for-seniors-extendable-16-to-31-inches-stainless-steel-telescopic-shoe-aid-for-men-women' },
  birdFeeder: { name: 'Clear window bird feeder', note: 'Watch the birds from your favorite chair.', path: '/products/new-window-type-bird-feeder-reusable-tray-waterproof-transparent-squirrel-food-container-outdoor-suction-cup-installation-1' },
  photoAlbum: { name: '4×6 photo album', note: 'Holds family pictures you can pass around the table.', path: '/products/4x6-photo-album-with-100-pockets-mini-cute-cartoon-style-portable-large-capacity-book-ideal-for-family-graduation-travel' },
  planner2027: { name: '2027 weekly and monthly planner', note: 'Appointments, notes and to-dos in one place.', path: '/products/2027-planner-140-pages-weekly-and-monthly-layout-schedule-planner-with-colored-index-tabs-note-pages-and-priority-management-annual-planning-back-to-school-supplies-office-supplies-christmas-gifts' },
  utensils: { name: 'Bendable, easy-grip utensil set', note: 'Thicker handles that can be easier to hold.', path: '/products/adaptive-utensils-set-stainless-steel-bendable-cutlery-set-for-hand-tremors-elderly-arthritis-parkinsons-built-up-utensils' },
  grip: { name: 'Silicone utensil grip', note: 'Slips onto the forks and spoons you already own.', path: '/products/silicone-weighted-utensils-for-elderly-users-senior-friendly-kitchen-tool-for-weak-hand-and-rehabilitation-use-55kf' },
  relics: { name: 'Relics of the Century', note: 'Courtney’s book of everyday things from decades past.', path: '/products/relics-of-the-century-book' },
  military: { name: 'Living Legacy Planner: Military Edition', note: 'For service members, veterans and their families.', path: '/products/living-legacy-planner-military-deployment-family-readiness-edition' },
} satisfies Record<string, StorePick>;

type Key = keyof typeof ITEMS;

// Blog article (file name without .md) → items that fit it.
const ARTICLES: Record<string, Key[]> = {
  'adult-bibs-guide': ['utensils', 'grip'],
  'asking-for-help-does-not-mean-losing-independence': ['reacher', 'shoeHorn'],
  'emergency-key-lockbox': ['keySafe'],
  'fun-activities-for-seniors-at-home': ['birdFeeder', 'relics'],
  'gifts-for-seniors-who-have-everything': ['birdFeeder', 'photoAlbum', 'relics'],
  'low-cost-hobbies-and-activities-for-seniors': ['birdFeeder'],
  'meaningful-conversations-and-family-memories': ['photoAlbum', 'relics'],
  'monthly-family-preparedness-checklist': ['planner2027'],
  'practical-gifts-that-make-life-easier-for-seniors': ['birdFeeder', 'reacher', 'photoAlbum'],
  'small-home-changes-for-aging-in-place': ['nightLight', 'reacher'],
  'supporting-older-veterans-and-their-families': ['military'],
  'the-gift-of-family-organization': ['planner2027'],
};

// Other pages → items that fit them.
const PAGES: Record<string, Key[]> = {
  'memory-lane': ['photoAlbum'],
};

/** Items for a page, with links tagged so the store can see which page sent the visitor. */
export function storePicks(id: string): { name: string; note: string; href: string }[] {
  const keys = ARTICLES[id] ?? PAGES[id] ?? [];
  return keys.map((k) => ({ name: ITEMS[k].name, note: ITEMS[k].note, href: storeLink(ITEMS[k].path, `picks-${id}`) }));
}
