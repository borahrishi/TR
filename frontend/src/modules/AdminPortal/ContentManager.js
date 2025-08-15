import React, { useState } from 'react';

const ContentManager = () => {
  const [activeTab, setActiveTab] = useState('pages');
  const [pages, setPages] = useState([
    { id: 1, title: 'Homepage', status: 'Published', lastModified: '2024-01-15' },
    { id: 2, title: 'About Us', status: 'Published', lastModified: '2024-01-14' },
    { id: 3, title: 'Products', status: 'Draft', lastModified: '2024-01-13' },
    { id: 4, title: 'Contact', status: 'Published', lastModified: '2024-01-12' }
  ]);

  const [media, setMedia] = useState([
    { id: 1, name: 'hero-image.jpg', type: 'Image', size: '2.3 MB', uploadDate: '2024-01-15' },
    { id: 2, name: 'product-banner.png', type: 'Image', size: '1.8 MB', uploadDate: '2024-01-14' },
    { id: 3, name: 'about-video.mp4', type: 'Video', size: '15.2 MB', uploadDate: '2024-01-13' }
  ]);

  const handleCreatePage = () => {
    const newPage = {
      id: pages.length + 1,
      title: 'New Page',
      status: 'Draft',
      lastModified: new Date().toISOString().split('T')[0]
    };
    setPages([...pages, newPage]);
  };

  const handleDeletePage = (id) => {
    if (window.confirm('Are you sure you want to delete this page?')) {
      setPages(pages.filter(page => page.id !== id));
    }
  };

  const handleUploadMedia = () => {
    // Simulate file upload
    const newMedia = {
      id: media.length + 1,
      name: 'new-upload.jpg',
      type: 'Image',
      size: '1.5 MB',
      uploadDate: new Date().toISOString().split('T')[0]
    };
    setMedia([...media, newMedia]);
    alert('File uploaded successfully!');
  };

  const handleDeleteMedia = (id) => {
    if (window.confirm('Are you sure you want to delete this media file?')) {
      setMedia(media.filter(item => item.id !== id));
    }
  };

  return (
    <div className="p-6">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800">Content Manager</h1>
        <p className="text-gray-600 mt-2">Manage your website content, pages, and media files.</p>
      </div>

      {/* Tabs */}
      <div className="mb-6">
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setActiveTab('pages')}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'pages'
                  ? 'border-emerald-500 text-emerald-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Pages
            </button>
            <button
              onClick={() => setActiveTab('media')}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'media'
                  ? 'border-emerald-500 text-emerald-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Media Library
            </button>
            <button
              onClick={() => setActiveTab('templates')}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'templates'
                  ? 'border-emerald-500 text-emerald-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Templates
            </button>
          </nav>
        </div>
      </div>

      {/* Pages Tab */}
      {activeTab === 'pages' && (
        <div className="bg-white rounded-lg shadow-sm border">
          <div className="p-6 border-b">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-bold text-gray-800">Website Pages</h2>
              <button
                onClick={handleCreatePage}
                className="bg-emerald-600 text-white px-4 py-2 rounded-md hover:bg-emerald-700 transition-colors"
              >
                Create New Page
              </button>
            </div>
          </div>
          
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="text-left py-3 px-6 font-medium text-gray-600">Title</th>
                  <th className="text-left py-3 px-6 font-medium text-gray-600">Status</th>
                  <th className="text-left py-3 px-6 font-medium text-gray-600">Last Modified</th>
                  <th className="text-left py-3 px-6 font-medium text-gray-600">Actions</th>
                </tr>
              </thead>
              <tbody>
                {pages.map((page) => (
                  <tr key={page.id} className="border-b hover:bg-gray-50">
                    <td className="py-4 px-6 font-medium text-gray-800">{page.title}</td>
                    <td className="py-4 px-6">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        page.status === 'Published' 
                          ? 'bg-green-100 text-green-800'
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {page.status}
                      </span>
                    </td>
                    <td className="py-4 px-6 text-gray-700">{page.lastModified}</td>
                    <td className="py-4 px-6">
                      <div className="flex space-x-2">
                        <button className="text-blue-600 hover:text-blue-800 text-sm font-medium">
                          Edit
                        </button>
                        <button className="text-green-600 hover:text-green-800 text-sm font-medium">
                          Preview
                        </button>
                        <button 
                          onClick={() => handleDeletePage(page.id)}
                          className="text-red-600 hover:text-red-800 text-sm font-medium"
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Media Tab */}
      {activeTab === 'media' && (
        <div className="bg-white rounded-lg shadow-sm border">
          <div className="p-6 border-b">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-bold text-gray-800">Media Library</h2>
              <button
                onClick={handleUploadMedia}
                className="bg-emerald-600 text-white px-4 py-2 rounded-md hover:bg-emerald-700 transition-colors"
              >
                Upload Media
              </button>
            </div>
          </div>
          
          <div className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {media.map((item) => (
                <div key={item.id} className="border rounded-lg p-4 hover:shadow-md transition-shadow">
                  <div className="flex items-center justify-center h-32 bg-gray-100 rounded mb-3">
                    {item.type === 'Image' ? (
                      <svg className="w-12 h-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                      </svg>
                    ) : (
                      <svg className="w-12 h-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                      </svg>
                    )}
                  </div>
                  <h3 className="font-medium text-gray-800 truncate">{item.name}</h3>
                  <p className="text-sm text-gray-600">{item.type} • {item.size}</p>
                  <p className="text-xs text-gray-500 mt-1">{item.uploadDate}</p>
                  <div className="flex space-x-2 mt-3">
                    <button className="text-blue-600 hover:text-blue-800 text-sm font-medium">
                      View
                    </button>
                    <button 
                      onClick={() => handleDeleteMedia(item.id)}
                      className="text-red-600 hover:text-red-800 text-sm font-medium"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Templates Tab */}
      {activeTab === 'templates' && (
        <div className="bg-white rounded-lg shadow-sm border">
          <div className="p-6 border-b">
            <h2 className="text-xl font-bold text-gray-800">Page Templates</h2>
          </div>
          
          <div className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              <div className="border rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="h-32 bg-gray-100 rounded mb-3 flex items-center justify-center">
                  <span className="text-gray-500">Template Preview</span>
                </div>
                <h3 className="font-medium text-gray-800">Homepage Template</h3>
                <p className="text-sm text-gray-600 mt-1">Modern homepage with hero section and features</p>
                <button className="mt-3 bg-emerald-600 text-white px-3 py-1 rounded text-sm hover:bg-emerald-700 transition-colors">
                  Use Template
                </button>
              </div>
              
              <div className="border rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="h-32 bg-gray-100 rounded mb-3 flex items-center justify-center">
                  <span className="text-gray-500">Template Preview</span>
                </div>
                <h3 className="font-medium text-gray-800">Product Page Template</h3>
                <p className="text-sm text-gray-600 mt-1">E-commerce product page with gallery and details</p>
                <button className="mt-3 bg-emerald-600 text-white px-3 py-1 rounded text-sm hover:bg-emerald-700 transition-colors">
                  Use Template
                </button>
              </div>
              
              <div className="border rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="h-32 bg-gray-100 rounded mb-3 flex items-center justify-center">
                  <span className="text-gray-500">Template Preview</span>
                </div>
                <h3 className="font-medium text-gray-800">Blog Post Template</h3>
                <p className="text-sm text-gray-600 mt-1">Clean blog post layout with sidebar</p>
                <button className="mt-3 bg-emerald-600 text-white px-3 py-1 rounded text-sm hover:bg-emerald-700 transition-colors">
                  Use Template
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ContentManager;