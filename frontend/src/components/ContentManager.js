import React, { useState, useEffect } from 'react';
import { 
  FileText, Globe, Edit, Eye, Plus, Trash2, Save, X, 
  Image, Video, Type, Button, Layout, Grid, Star, 
  MessageSquare, Mail, Package, DollarSign, HelpCircle,
  ImageIcon, Map, Share2, Code, Move, Settings
} from 'lucide-react';

const ContentManager = () => {
  const [websites, setWebsites] = useState([]);
  const [selectedWebsite, setSelectedWebsite] = useState(null);
  const [pages, setPages] = useState([]);
  const [selectedPage, setSelectedPage] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [showComponentPalette, setShowComponentPalette] = useState(false);
  const [draggedComponent, setDraggedComponent] = useState(null);

  const componentTypes = {
    text: { icon: Type, label: 'Text Block', color: 'text-blue-600' },
    image: { icon: ImageIcon, label: 'Image', color: 'text-green-600' },
    video: { icon: Video, label: 'Video', color: 'text-purple-600' },
    button: { icon: Button, label: 'Button', color: 'text-orange-600' },
    hero_section: { icon: Layout, label: 'Hero Section', color: 'text-indigo-600' },
    feature_grid: { icon: Grid, label: 'Feature Grid', color: 'text-emerald-600' },
    testimonial: { icon: Star, label: 'Testimonial', color: 'text-yellow-600' },
    contact_form: { icon: MessageSquare, label: 'Contact Form', color: 'text-red-600' },
    newsletter_signup: { icon: Mail, label: 'Newsletter', color: 'text-pink-600' },
    product_showcase: { icon: Package, label: 'Product Showcase', color: 'text-cyan-600' },
    pricing_table: { icon: DollarSign, label: 'Pricing Table', color: 'text-teal-600' },
    faq_section: { icon: HelpCircle, label: 'FAQ Section', color: 'text-gray-600' },
    gallery: { icon: Image, label: 'Gallery', color: 'text-violet-600' },
    map: { icon: Map, label: 'Map', color: 'text-blue-500' },
    social_feed: { icon: Share2, label: 'Social Feed', color: 'text-green-500' },
    custom_html: { icon: Code, label: 'Custom HTML', color: 'text-gray-800' }
  };

  const fetchWebsites = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/admin/websites`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('admin_token')}`
        }
      });
      
      if (response.ok) {
        const result = await response.json();
        setWebsites(result.data || []);
        if (result.data && result.data.length > 0 && !selectedWebsite) {
          setSelectedWebsite(result.data[0]);
        }
      }
    } catch (error) {
      console.error('Error fetching websites:', error);
    }
  };

  const fetchPages = async (websiteId) => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/admin/pages/${websiteId}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('admin_token')}`
        }
      });
      
      if (response.ok) {
        const result = await response.json();
        setPages(result.data || []);
      }
    } catch (error) {
      console.error('Error fetching pages:', error);
    }
  };

  useEffect(() => {
    fetchWebsites();
  }, []);

  useEffect(() => {
    if (selectedWebsite) {
      fetchPages(selectedWebsite.id);
    }
  }, [selectedWebsite]);

  const ComponentPalette = () => (
    <div className="w-80 bg-white border-l border-gray-200 h-full overflow-y-auto">
      <div className="p-4 border-b border-gray-200">
        <div className="flex justify-between items-center">
          <h3 className="text-lg font-semibold">Components</h3>
          <button
            onClick={() => setShowComponentPalette(false)}
            className="p-1 hover:bg-gray-100 rounded"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <p className="text-sm text-gray-600">Drag components to add to your page</p>
      </div>
      
      <div className="p-4 space-y-2">
        {Object.entries(componentTypes).map(([type, { icon: Icon, label, color }]) => (
          <div
            key={type}
            draggable
            onDragStart={() => setDraggedComponent(type)}
            className="flex items-center space-x-3 p-3 border border-gray-200 rounded-lg cursor-move hover:bg-gray-50 hover:border-emerald-300"
          >
            <Icon className={`h-5 w-5 ${color}`} />
            <span className="text-sm font-medium">{label}</span>
          </div>
        ))}
      </div>
    </div>
  );

  const ComponentEditor = ({ component, onUpdate, onDelete }) => {
    const [editing, setEditing] = useState(false);
    const [componentData, setComponentData] = useState(component);

    const ComponentIcon = componentTypes[component.type]?.icon || Type;

    const handleSave = () => {
      onUpdate(componentData);
      setEditing(false);
    };

    return (
      <div className="border border-gray-200 rounded-lg p-4 bg-white hover:border-emerald-300 group">
        <div className="flex justify-between items-start mb-3">
          <div className="flex items-center space-x-2">
            <ComponentIcon className={`h-5 w-5 ${componentTypes[component.type]?.color || 'text-gray-600'}`} />
            <span className="font-medium">{component.title}</span>
            <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
              {componentTypes[component.type]?.label || component.type}
            </span>
          </div>
          <div className="flex items-center space-x-1 opacity-0 group-hover:opacity-100 transition-opacity">
            <button
              onClick={() => setEditing(!editing)}
              className="p-1 hover:bg-gray-100 rounded"
            >
              <Settings className="h-4 w-4" />
            </button>
            <button
              onClick={() => onDelete(component.id)}
              className="p-1 hover:bg-gray-100 rounded text-red-600"
            >
              <Trash2 className="h-4 w-4" />
            </button>
            <button className="p-1 hover:bg-gray-100 rounded cursor-move">
              <Move className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* Component Preview */}
        <div className="bg-gray-50 rounded p-3 mb-3">
          {component.type === 'hero_section' && (
            <div className="text-center">
              <h2 className="text-xl font-bold mb-2">{component.content?.headline || 'Hero Headline'}</h2>
              <p className="text-gray-600 mb-3">{component.content?.subheadline || 'Hero subheadline text'}</p>
              <button className="bg-emerald-600 text-white px-4 py-2 rounded">
                {component.content?.cta_text || 'Call to Action'}
              </button>
            </div>
          )}
          
          {component.type === 'text' && (
            <div>
              <h3 className="font-semibold mb-2">{component.content?.title || 'Text Title'}</h3>
              <p className="text-gray-600">{component.content?.text || 'Your text content goes here...'}</p>
            </div>
          )}
          
          {component.type === 'feature_grid' && (
            <div>
              <h3 className="font-semibold mb-3">{component.content?.title || 'Features'}</h3>
              <div className="grid grid-cols-2 gap-3">
                {(component.content?.features || [{}, {}]).slice(0, 4).map((feature, index) => (
                  <div key={index} className="text-center">
                    <div className="text-2xl mb-1">{feature.icon || '✨'}</div>
                    <div className="font-medium text-sm">{feature.title || `Feature ${index + 1}`}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          {/* Add more component previews */}
          {!['hero_section', 'text', 'feature_grid'].includes(component.type) && (
            <div className="text-center text-gray-500">
              <ComponentIcon className="h-8 w-8 mx-auto mb-2" />
              <span className="text-sm">{componentTypes[component.type]?.label || component.type}</span>
            </div>
          )}
        </div>

        {/* Component Editor */}
        {editing && (
          <div className="border-t border-gray-200 pt-3">
            <div className="space-y-3">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                <input
                  type="text"
                  value={componentData.title}
                  onChange={(e) => setComponentData({ ...componentData, title: e.target.value })}
                  className="w-full p-2 border border-gray-300 rounded focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              {component.type === 'hero_section' && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Headline</label>
                    <input
                      type="text"
                      value={componentData.content?.headline || ''}
                      onChange={(e) => setComponentData({
                        ...componentData,
                        content: { ...componentData.content, headline: e.target.value }
                      })}
                      className="w-full p-2 border border-gray-300 rounded focus:ring-2 focus:ring-emerald-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Subheadline</label>
                    <textarea
                      value={componentData.content?.subheadline || ''}
                      onChange={(e) => setComponentData({
                        ...componentData,
                        content: { ...componentData.content, subheadline: e.target.value }
                      })}
                      rows="2"
                      className="w-full p-2 border border-gray-300 rounded focus:ring-2 focus:ring-emerald-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Button Text</label>
                    <input
                      type="text"
                      value={componentData.content?.cta_text || ''}
                      onChange={(e) => setComponentData({
                        ...componentData,
                        content: { ...componentData.content, cta_text: e.target.value }
                      })}
                      className="w-full p-2 border border-gray-300 rounded focus:ring-2 focus:ring-emerald-500"
                    />
                  </div>
                </>
              )}

              {component.type === 'text' && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Text Title</label>
                    <input
                      type="text"
                      value={componentData.content?.title || ''}
                      onChange={(e) => setComponentData({
                        ...componentData,
                        content: { ...componentData.content, title: e.target.value }
                      })}
                      className="w-full p-2 border border-gray-300 rounded focus:ring-2 focus:ring-emerald-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Content</label>
                    <textarea
                      value={componentData.content?.text || ''}
                      onChange={(e) => setComponentData({
                        ...componentData,
                        content: { ...componentData.content, text: e.target.value }
                      })}
                      rows="4"
                      className="w-full p-2 border border-gray-300 rounded focus:ring-2 focus:ring-emerald-500"
                    />
                  </div>
                </>
              )}

              <div className="flex justify-end space-x-2">
                <button
                  onClick={() => setEditing(false)}
                  className="px-3 py-1 text-sm text-gray-600 hover:text-gray-800"
                >
                  Cancel
                </button>
                <button
                  onClick={handleSave}
                  className="px-3 py-1 text-sm bg-emerald-600 text-white rounded hover:bg-emerald-700"
                >
                  Save
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    );
  };

  const handleAddComponent = (type) => {
    if (!selectedPage) return;

    const newComponent = {
      id: `comp_${Date.now()}`,
      type: type,
      title: `New ${componentTypes[type]?.label || type}`,
      content: getDefaultContent(type),
      settings: {},
      styles: {},
      is_active: true,
      order: selectedPage.components.length
    };

    const updatedComponents = [...selectedPage.components, newComponent];
    setSelectedPage({ ...selectedPage, components: updatedComponents });
  };

  const getDefaultContent = (type) => {
    switch (type) {
      case 'hero_section':
        return {
          headline: 'Your Amazing Headline',
          subheadline: 'Compelling subheadline that explains your value proposition',
          cta_text: 'Get Started',
          cta_link: '#',
          background_image: ''
        };
      case 'text':
        return {
          title: 'Section Title',
          text: 'Your content goes here. This is a text block where you can add any information you want to share.'
        };
      case 'feature_grid':
        return {
          title: 'Our Features',
          features: [
            { icon: '✨', title: 'Feature One', description: 'Description of feature one' },
            { icon: '🚀', title: 'Feature Two', description: 'Description of feature two' },
            { icon: '💎', title: 'Feature Three', description: 'Description of feature three' }
          ]
        };
      default:
        return {};
    }
  };

  const handleUpdateComponent = (updatedComponent) => {
    const updatedComponents = selectedPage.components.map(comp =>
      comp.id === updatedComponent.id ? updatedComponent : comp
    );
    setSelectedPage({ ...selectedPage, components: updatedComponents });
  };

  const handleDeleteComponent = (componentId) => {
    const updatedComponents = selectedPage.components.filter(comp => comp.id !== componentId);
    setSelectedPage({ ...selectedPage, components: updatedComponents });
  };

  const handleSavePage = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/admin/pages/${selectedPage.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('admin_token')}`
        },
        body: JSON.stringify({
          components: selectedPage.components
        })
      });

      if (response.ok) {
        alert('Page saved successfully!');
        setIsEditing(false);
      } else {
        alert('Failed to save page');
      }
    } catch (error) {
      console.error('Error saving page:', error);
      alert('Failed to save page');
    }
  };

  return (
    <div className="h-full flex">
      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white border-b border-gray-200 p-6">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-3xl font-bold text-gray-900">Content Manager</h2>
              <p className="text-gray-600 mt-1">
                Manage website content with drag-and-drop editing
              </p>
            </div>
            <div className="flex items-center space-x-4">
              {selectedPage && (
                <>
                  <button
                    onClick={() => setShowComponentPalette(!showComponentPalette)}
                    className="flex items-center space-x-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
                  >
                    <Plus className="h-4 w-4" />
                    <span>Add Component</span>
                  </button>
                  {isEditing && (
                    <button
                      onClick={handleSavePage}
                      className="flex items-center space-x-2 bg-emerald-600 text-white px-6 py-2 rounded-lg hover:bg-emerald-700"
                    >
                      <Save className="h-4 w-4" />
                      <span>Save Changes</span>
                    </button>
                  )}
                  <button
                    onClick={() => setIsEditing(!isEditing)}
                    className={`flex items-center space-x-2 px-4 py-2 rounded-lg ${
                      isEditing 
                        ? 'bg-red-100 text-red-700 hover:bg-red-200' 
                        : 'bg-blue-100 text-blue-700 hover:bg-blue-200'
                    }`}
                  >
                    {isEditing ? <X className="h-4 w-4" /> : <Edit className="h-4 w-4" />}
                    <span>{isEditing ? 'Cancel Edit' : 'Edit Page'}</span>
                  </button>
                </>
              )}
            </div>
          </div>

          {/* Website and Page Selector */}
          <div className="flex items-center space-x-4 mt-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Website</label>
              <select
                value={selectedWebsite?.id || ''}
                onChange={(e) => {
                  const website = websites.find(w => w.id === e.target.value);
                  setSelectedWebsite(website);
                  setSelectedPage(null);
                }}
                className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
              >
                {websites.map(website => (
                  <option key={website.id} value={website.id}>
                    {website.name} ({website.domain})
                  </option>
                ))}
              </select>
            </div>

            {selectedWebsite && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Page</label>
                <select
                  value={selectedPage?.id || ''}
                  onChange={(e) => {
                    const page = pages.find(p => p.id === e.target.value);
                    setSelectedPage(page);
                  }}
                  className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
                >
                  <option value="">Select a page</option>
                  {pages.map(page => (
                    <option key={page.id} value={page.id}>
                      {page.title} (/{page.slug})
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>
        </div>

        {/* Page Editor */}
        <div className="flex-1 overflow-auto p-6 bg-gray-50">
          {selectedPage ? (
            <div className="max-w-4xl mx-auto">
              <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
                <h3 className="text-xl font-bold mb-2">{selectedPage.title}</h3>
                <p className="text-gray-600 mb-4">
                  Edit the components below to customize your page content
                </p>
                
                {isEditing && (
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
                    <p className="text-blue-800 text-sm">
                      🎨 You're in edit mode! Click on components to modify them, drag from the component palette to add new ones.
                    </p>
                  </div>
                )}
              </div>

              {/* Page Components */}
              <div
                className="space-y-4"
                onDragOver={(e) => e.preventDefault()}
                onDrop={(e) => {
                  e.preventDefault();
                  if (draggedComponent) {
                    handleAddComponent(draggedComponent);
                    setDraggedComponent(null);
                  }
                }}
              >
                {selectedPage.components
                  .sort((a, b) => a.order - b.order)
                  .map((component) => (
                    <ComponentEditor
                      key={component.id}
                      component={component}
                      onUpdate={handleUpdateComponent}
                      onDelete={handleDeleteComponent}
                    />
                  ))}

                {selectedPage.components.length === 0 && (
                  <div className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center">
                    <Layout className="mx-auto h-12 w-12 text-gray-400" />
                    <h3 className="mt-2 text-sm font-medium text-gray-900">No components yet</h3>
                    <p className="mt-1 text-sm text-gray-500">
                      Add components from the palette to build your page.
                    </p>
                    <button
                      onClick={() => setShowComponentPalette(true)}
                      className="mt-4 px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700"
                    >
                      Add Your First Component
                    </button>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="text-center py-12">
              <FileText className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-lg font-medium text-gray-900">Select a page to edit</h3>
              <p className="mt-1 text-gray-500">
                Choose a website and page from the dropdowns above to start editing content.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Component Palette */}
      {showComponentPalette && <ComponentPalette />}
    </div>
  );
};

export default ContentManager;