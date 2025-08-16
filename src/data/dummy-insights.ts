import { ShopifyInsights } from '@/types/shopify-insights';

export const dummyInsights: ShopifyInsights = {
  storeUrl: 'memy.co.in',
  storeName: 'Memy Fashion',
  lastAnalyzed: new Date().toISOString(),
  totalProducts: 245,
  averagePrice: 89.99,
  categoriesCount: 12,
  products: [
    {
      id: '1',
      name: 'Premium Cotton T-Shirt',
      price: '$29.99',
      compareAtPrice: '$39.99',
      image: '/placeholder.svg',
      category: 'T-Shirts',
      inStock: true,
      description: 'Comfortable premium cotton t-shirt with modern fit'
    },
    {
      id: '2',
      name: 'Denim Jacket Classic',
      price: '$89.99',
      compareAtPrice: '$119.99',
      image: '/placeholder.svg',
      category: 'Jackets',
      inStock: true,
      description: 'Vintage-style denim jacket with premium finish'
    },
    {
      id: '3',
      name: 'Summer Floral Dress',
      price: '$65.99',
      image: '/placeholder.svg',
      category: 'Dresses',
      inStock: false,
      description: 'Beautiful floral pattern dress perfect for summer'
    },
    {
      id: '4',
      name: 'Athletic Sneakers Pro',
      price: '$129.99',
      compareAtPrice: '$159.99',
      image: '/placeholder.svg',
      category: 'Footwear',
      inStock: true,
      description: 'High-performance athletic sneakers with advanced cushioning'
    },
    {
      id: '5',
      name: 'Leather Crossbody Bag',
      price: '$89.99',
      image: '/placeholder.svg',
      category: 'Accessories',
      inStock: true,
      description: 'Genuine leather crossbody bag with adjustable strap'
    }
  ],
  heroProducts: [
    {
      id: '1',
      name: 'Premium Cotton T-Shirt',
      price: '$29.99',
      image: '/placeholder.svg',
      position: 1
    },
    {
      id: '2',
      name: 'Denim Jacket Classic',
      price: '$89.99',
      image: '/placeholder.svg',
      position: 2
    },
    {
      id: '4',
      name: 'Athletic Sneakers Pro',
      price: '$129.99',
      image: '/placeholder.svg',
      position: 3
    }
  ],
  policies: [
    {
      id: '1',
      name: 'Privacy Policy',
      content: 'We respect your privacy and are committed to protecting your personal data...',
      lastUpdated: '2024-01-15'
    },
    {
      id: '2',
      name: 'Return & Refund Policy',
      content: 'We offer 30-day returns on all items in original condition...',
      lastUpdated: '2024-01-10'
    },
    {
      id: '3',
      name: 'Shipping Policy',
      content: 'Free shipping on orders over $75. Standard delivery 3-7 business days...',
      lastUpdated: '2024-01-20'
    }
  ],
  faqs: [
    {
      id: '1',
      question: 'What is your return policy?',
      answer: 'We offer 30-day returns on all items in original condition with tags attached.',
      category: 'Returns'
    },
    {
      id: '2',
      question: 'How long does shipping take?',
      answer: 'Standard shipping takes 3-7 business days. Express shipping is available for 1-2 day delivery.',
      category: 'Shipping'
    },
    {
      id: '3',
      question: 'Do you ship internationally?',
      answer: 'Yes, we ship to over 50 countries worldwide. International shipping rates apply.',
      category: 'Shipping'
    },
    {
      id: '4',
      question: 'How can I track my order?',
      answer: 'Once your order ships, you will receive a tracking number via email.',
      category: 'Orders'
    }
  ],
  socialMedia: [
    {
      platform: 'Instagram',
      handle: '@memyfashion',
      url: 'https://instagram.com/memyfashion',
      verified: true,
      followerCount: 25400
    },
    {
      platform: 'Facebook',
      handle: 'Memy Fashion',
      url: 'https://facebook.com/memyfashion',
      verified: false,
      followerCount: 12300
    },
    {
      platform: 'TikTok',
      handle: '@memyfashion',
      url: 'https://tiktok.com/@memyfashion',
      verified: true,
      followerCount: 8900
    }
  ],
  contactInfo: [
    {
      type: 'email',
      value: 'hello@memy.co.in',
      label: 'General Inquiries',
      primary: true
    },
    {
      type: 'email',
      value: 'support@memy.co.in',
      label: 'Customer Support',
      primary: false
    },
    {
      type: 'phone',
      value: '+91 98765 43210',
      label: 'Customer Service',
      primary: true
    },
    {
      type: 'address',
      value: '123 Fashion Street, Mumbai, Maharashtra 400001, India',
      label: 'Headquarters',
      primary: true
    }
  ],
  brandInfo: {
    about: 'Memy Fashion is a premium clothing brand founded in 2018, dedicated to creating sustainable and stylish fashion for the modern consumer.',
    description: 'We believe fashion should be accessible, sustainable, and empowering. Our collections blend contemporary design with timeless elegance.',
    founded: '2018',
    headquarters: 'Mumbai, India',
    mission: 'To create sustainable fashion that empowers individuals to express their unique style while respecting our planet.'
  },
  importantLinks: [
    {
      id: '1',
      name: 'Order Tracking',
      url: 'https://memy.co.in/track-order',
      category: 'Customer Service',
      description: 'Track your order status and shipping information'
    },
    {
      id: '2',
      name: 'Size Guide',
      url: 'https://memy.co.in/size-guide',
      category: 'Help',
      description: 'Find your perfect fit with our detailed size guide'
    },
    {
      id: '3',
      name: 'Contact Us',
      url: 'https://memy.co.in/contact',
      category: 'Support',
      description: 'Get in touch with our customer support team'
    },
    {
      id: '4',
      name: 'Blog',
      url: 'https://memy.co.in/blog',
      category: 'Content',
      description: 'Latest fashion trends and styling tips'
    },
    {
      id: '5',
      name: 'Careers',
      url: 'https://memy.co.in/careers',
      category: 'Company',
      description: 'Join our team and help shape the future of fashion'
    }
  ]
};