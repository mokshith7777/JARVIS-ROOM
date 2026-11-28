import type { PaymentConfig, ScreenConfig } from '../types/studio';

export const API_BASE_URL: string =
  (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/+$/, '') || '';

export const PAYMENT_CONFIG: PaymentConfig = {
  upiId: '9391050634@ibl',
  originalPriceDisplay: '₹49',
  priceDisplay: '₹19',
  amountInr: 19,
  jarvisProApkUrl: 'https://github.com/mokshith7777/Jarvis-android-/releases/latest',
  timeJApkUrl: 'https://github.com/mokshith7777/Jarvis-android-/releases'
};

export const EXTERNAL_ASSETS = {
  introVideo: '/assets/intro-flight.mp4',
  hallLeftFrame: '/assets/mjolnir.jpg',
  hallRightFrame: '/assets/arc-reactor-mark1.jpg'
} as const;

export const SCREENS_CONFIG: ScreenConfig[] = [
  {
    tag: 'MAIN MONITOR · 01',
    title: '3D Portfolio',
    url: 'https://mokshith7777.github.io/portfolio-3d/',
    displayUrl: 'mokshith7777.github.io/portfolio-3d',
    cta: 'Open 3D Portfolio ↗',
    embed: true,
    body: 'Interactive 3D portfolio hosted on GitHub Pages.'
  },
  {
    tag: 'SIDE LAPTOP · 02',
    title: '@mokxith_jarvis · Instagram',
    url: 'https://www.instagram.com/mokxith_jarvis?bqrl=MTF3bWFycmprOWlobA==',
    displayUrl: 'instagram.com/mokxith_jarvis',
    cta: 'Open Instagram ↗',
    embed: false,
    body: 'Follow @mokxith_jarvis on Instagram for JARVIS builds, 3D room updates, and studio previews.'
  },
  {
    tag: 'DESK TABLET · 03',
    title: 'JARVIS AI Portfolio',
    url: 'https://mokshith7777.github.io/jarvis-ai-portfolio/',
    displayUrl: 'mokshith7777.github.io/jarvis-ai-portfolio',
    cta: 'Open JARVIS AI Portfolio ↗',
    embed: true,
    body: 'JARVIS AI portfolio showcasing autonomous agent projects and interactive web builds.'
  }
];
