export interface Product {
  id: string;
  name: string;
  price: string;
  compareAtPrice?: string;
  image: string;
  category: string;
  inStock: boolean;
  description: string;
}

export interface HeroProduct {
  id: string;
  name: string;
  price: string;
  image: string;
  position: number;
}

export interface StorePolicy {
  id: string;
  name: string;
  content: string;
  lastUpdated: string;
}

export interface FAQ {
  id: string;
  question: string;
  answer: string;
  category: string;
}

export interface SocialMedia {
  platform: string;
  handle: string;
  url: string;
  verified: boolean;
  followerCount?: number;
}

export interface ContactInfo {
  type: 'email' | 'phone' | 'address';
  value: string;
  label: string;
  primary: boolean;
}

export interface BrandInfo {
  about: string;
  description: string;
  founded?: string;
  headquarters?: string;
  mission?: string;
}

export interface ImportantLink {
  id: string;
  name: string;
  url: string;
  category: string;
  description: string;
}

export interface ShopifyInsights {
  storeUrl: string;
  storeName: string;
  lastAnalyzed: string;
  products: Product[];
  heroProducts: HeroProduct[];
  policies: StorePolicy[];
  faqs: FAQ[];
  socialMedia: SocialMedia[];
  contactInfo: ContactInfo[];
  brandInfo: BrandInfo;
  importantLinks: ImportantLink[];
  totalProducts: number;
  averagePrice: number;
  categoriesCount: number;
}

export interface AnalysisState {
  isLoading: boolean;
  data: ShopifyInsights | null;
  error: string | null;
}