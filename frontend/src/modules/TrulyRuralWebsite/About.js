import React from 'react';

const About = () => {
  return (
    <div className="min-h-screen bg-white">
      <div className="container mx-auto px-4 py-16">
        <h1 className="text-4xl font-bold text-center mb-8 text-emerald-600">About Truly Rural</h1>
        
        <div className="max-w-4xl mx-auto">
          <div className="prose prose-lg mx-auto">
            <p className="text-xl text-gray-700 mb-6">
              Truly Rural is dedicated to empowering rural communities through sustainable development, 
              education, and economic opportunities.
            </p>
            
            <h2 className="text-3xl font-bold text-emerald-600 mb-4">Our Mission</h2>
            <p className="text-gray-700 mb-6">
              To bridge the gap between rural and urban opportunities by providing access to resources, 
              technology, and markets that enable rural communities to thrive while preserving their 
              cultural heritage and natural environment.
            </p>
            
            <h2 className="text-3xl font-bold text-emerald-600 mb-4">Our Vision</h2>
            <p className="text-gray-700 mb-6">
              A world where rural communities are self-sufficient, prosperous, and valued for their 
              unique contributions to society and the environment.
            </p>
            
            <h2 className="text-3xl font-bold text-emerald-600 mb-4">What We Do</h2>
            <ul className="list-disc pl-6 text-gray-700">
              <li className="mb-2">Support local artisans and craftspeople through our D2C platform</li>
              <li className="mb-2">Provide educational resources and training programs</li>
              <li className="mb-2">Connect rural producers with global markets</li>
              <li className="mb-2">Promote sustainable and eco-friendly practices</li>
              <li className="mb-2">Preserve traditional skills and cultural heritage</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default About;