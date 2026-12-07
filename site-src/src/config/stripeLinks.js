// TODO(TEMPLATE): Replace each https://buy.stripe.com/YOUR_PAYMENT_LINK and
// customerPortal URL below with your own Stripe Payment Links & Customer Portal.
// Stripe Payment Links & Customer Portal for "Quick Search Sponsored" ad space.
// Replace the empty strings below with your live Stripe Payment Link URLs
// (https://buy.stripe.com/...) and Stripe Customer Portal URL
// (https://billing.stripe.com/p/login/...).

export const STRIPE_LINKS = {
  quickSearchWeekly: 'https://buy.stripe.com/YOUR_PAYMENT_LINK',
  quickSearchMonthly: 'https://buy.stripe.com/YOUR_PAYMENT_LINK',
  galleryWeekly: 'https://buy.stripe.com/YOUR_PAYMENT_LINK',
  galleryMonthly: 'https://buy.stripe.com/YOUR_PAYMENT_LINK',
  newsletterSingle: 'https://buy.stripe.com/YOUR_PAYMENT_LINK',
  newsletterFourPack: 'https://buy.stripe.com/YOUR_PAYMENT_LINK',
  pressRelease: 'https://buy.stripe.com/YOUR_PAYMENT_LINK',
  facebookBlast: 'https://buy.stripe.com/YOUR_PAYMENT_LINK',
  customerPortal: 'https://billing.stripe.com/p/login/YOUR_PORTAL_LINK',
};

export function isConfiguredStripeUrl(url) {
  return typeof url === 'string' && /^https:\/\/(buy|billing|checkout)\.stripe\.com\//i.test(url.trim());
}
