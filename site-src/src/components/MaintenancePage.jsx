import React from 'react';
import { Lock, Mail, Wrench } from 'lucide-react';

export default function MaintenancePage({ message }) {
  const siteName = import.meta.env.VITE_SITE_NAME || 'Welcome Newmarket';
  const contactEmail = import.meta.env.VITE_CONTACT_EMAIL || 'contact@welcomenewmarket.ca';

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col items-center justify-center px-4 py-12 text-slate-900">
      <div className="max-w-lg w-full bg-white border border-slate-200 rounded-2xl shadow-sm p-8 text-center">
        <div className="w-14 h-14 mx-auto mb-5 rounded-2xl bg-blue-50 text-blue-800 flex items-center justify-center">
          <Wrench className="w-7 h-7" />
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-slate-900 mb-3">
          {siteName} is Under Construction
        </h1>
        <p className="text-base text-slate-600 leading-relaxed mb-6">
          {message || 'We are currently setting up our local community hub. Please check back soon!'}
        </p>

        <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 mb-6 text-base text-slate-700">
          Questions or local business inquiries?{' '}
          <a
            href={`mailto:${contactEmail}`}
            className="inline-flex items-center gap-1.5 font-semibold text-blue-700 hover:underline"
          >
            <Mail className="w-4 h-4" />
            {contactEmail}
          </a>
        </div>

        <a
          href="/staff/login.html?redirect=/staff/modules.html"
          className="inline-flex items-center justify-center gap-2 min-h-[44px] px-5 py-2.5 rounded-xl bg-slate-900 text-white text-base font-semibold hover:bg-slate-800 transition-colors"
        >
          <Lock className="w-4 h-4" />
          Admin Sign In (Magic Link)
        </a>
      </div>
    </div>
  );
}
