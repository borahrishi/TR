import React from 'react';

const Impact = () => {
  return (
    <div className="min-h-screen bg-white">
      <div className="container mx-auto px-4 py-16">
        <h1 className="text-4xl font-bold text-center mb-8 text-emerald-600">Our Impact</h1>
        
        <div className="max-w-4xl mx-auto">
          {/* Impact Statistics */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-12">
            <div className="text-center p-6 bg-emerald-50 rounded-lg">
              <div className="text-4xl font-bold text-emerald-600 mb-2">500+</div>
              <div className="text-lg text-gray-700">Artisans Supported</div>
            </div>
            <div className="text-center p-6 bg-emerald-50 rounded-lg">
              <div className="text-4xl font-bold text-emerald-600 mb-2">50+</div>
              <div className="text-lg text-gray-700">Communities Reached</div>
            </div>
            <div className="text-center p-6 bg-emerald-50 rounded-lg">
              <div className="text-4xl font-bold text-emerald-600 mb-2">$2M+</div>
              <div className="text-lg text-gray-700">Revenue Generated</div>
            </div>
          </div>
          
          {/* Impact Stories */}
          <div className="prose prose-lg mx-auto">
            <h2 className="text-3xl font-bold text-emerald-600 mb-4">Success Stories</h2>
            
            <div className="bg-gray-50 p-6 rounded-lg mb-6">
              <h3 className="text-xl font-bold mb-2">Empowering Women Artisans</h3>
              <p className="text-gray-700">
                Through our platform, women artisans in rural villages have increased their income 
                by 300% on average, gaining financial independence and supporting their families.
              </p>
            </div>
            
            <div className="bg-gray-50 p-6 rounded-lg mb-6">
              <h3 className="text-xl font-bold mb-2">Preserving Traditional Crafts</h3>
              <p className="text-gray-700">
                We've helped preserve over 20 traditional craft techniques that were at risk of 
                being lost, ensuring they're passed down to future generations.
              </p>
            </div>
            
            <div className="bg-gray-50 p-6 rounded-lg mb-6">
              <h3 className="text-xl font-bold mb-2">Sustainable Practices</h3>
              <p className="text-gray-700">
                100% of our partner artisans use sustainable, eco-friendly materials and 
                production methods, contributing to environmental conservation.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Impact;