import React, { useState } from 'react';
import { Mail, CheckCircle, AlertCircle } from 'lucide-react';

const NewsletterSignup = () => {
  const [email, setEmail] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitStatus, setSubmitStatus] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    setSubmitStatus(null);

    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/newsletter/subscribe`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email }),
      });

      if (response.ok) {
        setSubmitStatus('success');
        setEmail('');
      } else {
        const data = await response.json();
        if (data.message && data.message.includes('already subscribed')) {
          setSubmitStatus('already_subscribed');
        } else {
          setSubmitStatus('error');
        }
      }
    } catch (error) {
      console.error('Error subscribing to newsletter:', error);
      setSubmitStatus('error');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <section className="py-20 bg-gradient-to-br from-emerald-600 to-emerald-700">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <div className="mb-8">
          <h2 className="text-4xl font-bold text-white mb-4">
            Stay Connected
          </h2>
          <p className="text-xl text-emerald-100 max-w-2xl mx-auto">
            Subscribe to our newsletter for updates on new brands, impact stories, 
            artisan features, and exclusive behind-the-scenes content.
          </p>
        </div>

        {submitStatus === 'success' && (
          <div className="mb-8 max-w-md mx-auto p-4 bg-white bg-opacity-20 backdrop-blur-sm border border-white border-opacity-30 rounded-lg flex items-center">
            <CheckCircle className="h-5 w-5 text-white mr-3" />
            <p className="text-white">
              Thank you for subscribing! Welcome to our community.
            </p>
          </div>
        )}

        {submitStatus === 'already_subscribed' && (
          <div className="mb-8 max-w-md mx-auto p-4 bg-white bg-opacity-20 backdrop-blur-sm border border-white border-opacity-30 rounded-lg flex items-center">
            <CheckCircle className="h-5 w-5 text-white mr-3" />
            <p className="text-white">
              You're already subscribed! Thank you for being part of our community.
            </p>
          </div>
        )}

        {submitStatus === 'error' && (
          <div className="mb-8 max-w-md mx-auto p-4 bg-red-500 bg-opacity-20 backdrop-blur-sm border border-red-300 border-opacity-30 rounded-lg flex items-center">
            <AlertCircle className="h-5 w-5 text-white mr-3" />
            <p className="text-white">
              Something went wrong. Please try again.
            </p>
          </div>
        )}

        <form onSubmit={handleSubmit} className="max-w-md mx-auto">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1 relative">
              <Mail className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full pl-12 pr-4 py-4 bg-white bg-opacity-90 backdrop-blur-sm border border-white border-opacity-30 rounded-lg focus:ring-2 focus:ring-white focus:border-white transition-all placeholder-gray-500"
                placeholder="Enter your email address"
              />
            </div>
            <button
              type="submit"
              disabled={isSubmitting}
              className="px-8 py-4 bg-white text-emerald-600 font-semibold rounded-lg hover:bg-gray-50 focus:ring-2 focus:ring-white focus:ring-offset-2 focus:ring-offset-emerald-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap"
            >
              {isSubmitting ? (
                <>
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-emerald-600 mr-3 inline-block"></div>
                  Subscribing...
                </>
              ) : (
                'Subscribe'
              )}
            </button>
          </div>
        </form>

        <div className="mt-8 text-emerald-100 text-sm">
          <p>
            Join 10,000+ others who believe in empowering rural communities. 
            <br />
            No spam, unsubscribe anytime.
          </p>
        </div>
      </div>
    </section>
  );
};

export default NewsletterSignup;