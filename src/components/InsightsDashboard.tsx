import { useState } from 'react';
import { ShopifyInsights } from '@/types/shopify-insights';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible';
import { 
  Search, 
  Download, 
  Package, 
  Star, 
  Shield, 
  HelpCircle, 
  Users, 
  Mail, 
  Info, 
  ExternalLink,
  ChevronDown,
  ChevronUp,
  TrendingUp,
  ShoppingBag,
  Calendar
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface InsightsDashboardProps {
  data: ShopifyInsights;
  onNewAnalysis: () => void;
}

export const InsightsDashboard = ({ data, onNewAnalysis }: InsightsDashboardProps) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [openSections, setOpenSections] = useState<Set<string>>(new Set(['overview', 'products']));
  const { toast } = useToast();

  const filteredProducts = data.products.filter(product =>
    product.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    product.category.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const toggleSection = (section: string) => {
    const newOpenSections = new Set(openSections);
    if (newOpenSections.has(section)) {
      newOpenSections.delete(section);
    } else {
      newOpenSections.add(section);
    }
    setOpenSections(newOpenSections);
  };

  const handleExport = () => {
    const dataStr = JSON.stringify(data, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
    
    const exportFileDefaultName = `${data.storeName.replace(/\s+/g, '_')}_insights.json`;
    
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();

    toast({
      title: "Export Successful",
      description: "Store insights have been exported to JSON file",
    });
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="w-full max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <Card className="p-6 bg-gradient-hero text-primary-foreground">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center space-y-4 md:space-y-0">
          <div>
            <h1 className="text-3xl font-bold mb-2">{data.storeName}</h1>
            <p className="text-primary-foreground/80 flex items-center space-x-2">
              <Calendar className="w-4 h-4" />
              <span>Analyzed on {formatDate(data.lastAnalyzed)}</span>
            </p>
          </div>
          <div className="flex space-x-3">
            <Button 
              onClick={handleExport}
              variant="secondary"
              className="flex items-center space-x-2"
            >
              <Download className="w-4 h-4" />
              <span>Export Data</span>
            </Button>
            <Button 
              onClick={onNewAnalysis}
              className="bg-primary-foreground text-primary hover:bg-primary-foreground/90"
            >
              New Analysis
            </Button>
          </div>
        </div>
      </Card>

      {/* Overview Stats */}
      <Collapsible 
        open={openSections.has('overview')} 
        onOpenChange={() => toggleSection('overview')}
      >
        <Card className="p-6">
          <CollapsibleTrigger className="flex items-center justify-between w-full text-left">
            <div className="flex items-center space-x-2">
              <TrendingUp className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-semibold">Store Overview</h2>
            </div>
            {openSections.has('overview') ? 
              <ChevronUp className="w-5 h-5 text-muted-foreground" /> : 
              <ChevronDown className="w-5 h-5 text-muted-foreground" />
            }
          </CollapsibleTrigger>
          <CollapsibleContent className="mt-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="text-center p-4 bg-primary-light rounded-lg">
                <Package className="w-8 h-8 text-primary mx-auto mb-2" />
                <div className="text-2xl font-bold text-foreground">{data.totalProducts}</div>
                <div className="text-sm text-muted-foreground">Total Products</div>
              </div>
              <div className="text-center p-4 bg-success-light rounded-lg">
                <TrendingUp className="w-8 h-8 text-success mx-auto mb-2" />
                <div className="text-2xl font-bold text-foreground">${data.averagePrice}</div>
                <div className="text-sm text-muted-foreground">Average Price</div>
              </div>
              <div className="text-center p-4 bg-warning-light rounded-lg">
                <ShoppingBag className="w-8 h-8 text-warning mx-auto mb-2" />
                <div className="text-2xl font-bold text-foreground">{data.categoriesCount}</div>
                <div className="text-sm text-muted-foreground">Categories</div>
              </div>
            </div>
          </CollapsibleContent>
        </Card>
      </Collapsible>

      {/* Products Section */}
      <Collapsible 
        open={openSections.has('products')} 
        onOpenChange={() => toggleSection('products')}
      >
        <Card className="p-6">
          <CollapsibleTrigger className="flex items-center justify-between w-full text-left mb-4">
            <div className="flex items-center space-x-2">
              <Package className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-semibold">Product Catalog ({data.products.length})</h2>
            </div>
            {openSections.has('products') ? 
              <ChevronUp className="w-5 h-5 text-muted-foreground" /> : 
              <ChevronDown className="w-5 h-5 text-muted-foreground" />
            }
          </CollapsibleTrigger>
          <CollapsibleContent>
            <div className="mb-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-muted-foreground w-4 h-4" />
                <Input
                  placeholder="Search products by name or category..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filteredProducts.map((product) => (
                <Card key={product.id} className="p-4 hover:shadow-md transition-shadow">
                  <div className="aspect-square bg-muted rounded-lg mb-3 flex items-center justify-center">
                    <Package className="w-12 h-12 text-muted-foreground" />
                  </div>
                  <h3 className="font-semibold mb-1">{product.name}</h3>
                  <p className="text-sm text-muted-foreground mb-2 line-clamp-2">{product.description}</p>
                  <div className="flex justify-between items-center mb-2">
                    <div className="flex items-center space-x-2">
                      <span className="font-bold text-primary">{product.price}</span>
                      {product.compareAtPrice && (
                        <span className="text-sm text-muted-foreground line-through">
                          {product.compareAtPrice}
                        </span>
                      )}
                    </div>
                    <Badge variant={product.inStock ? "default" : "secondary"}>
                      {product.inStock ? "In Stock" : "Out of Stock"}
                    </Badge>
                  </div>
                  <Badge variant="outline" className="text-xs">
                    {product.category}
                  </Badge>
                </Card>
              ))}
            </div>
          </CollapsibleContent>
        </Card>
      </Collapsible>

      {/* Hero Products */}
      <Collapsible 
        open={openSections.has('hero')} 
        onOpenChange={() => toggleSection('hero')}
      >
        <Card className="p-6">
          <CollapsibleTrigger className="flex items-center justify-between w-full text-left mb-4">
            <div className="flex items-center space-x-2">
              <Star className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-semibold">Hero Products ({data.heroProducts.length})</h2>
            </div>
            {openSections.has('hero') ? 
              <ChevronUp className="w-5 h-5 text-muted-foreground" /> : 
              <ChevronDown className="w-5 h-5 text-muted-foreground" />
            }
          </CollapsibleTrigger>
          <CollapsibleContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {data.heroProducts.map((product) => (
                <Card key={product.id} className="p-4 border-primary/20">
                  <div className="aspect-square bg-muted rounded-lg mb-3 flex items-center justify-center relative">
                    <Package className="w-12 h-12 text-muted-foreground" />
                    <Badge className="absolute top-2 right-2 bg-primary">
                      #{product.position}
                    </Badge>
                  </div>
                  <h3 className="font-semibold mb-1">{product.name}</h3>
                  <span className="font-bold text-primary">{product.price}</span>
                </Card>
              ))}
            </div>
          </CollapsibleContent>
        </Card>
      </Collapsible>

      {/* Store Policies */}
      <Collapsible 
        open={openSections.has('policies')} 
        onOpenChange={() => toggleSection('policies')}
      >
        <Card className="p-6">
          <CollapsibleTrigger className="flex items-center justify-between w-full text-left mb-4">
            <div className="flex items-center space-x-2">
              <Shield className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-semibold">Store Policies ({data.policies.length})</h2>
            </div>
            {openSections.has('policies') ? 
              <ChevronUp className="w-5 h-5 text-muted-foreground" /> : 
              <ChevronDown className="w-5 h-5 text-muted-foreground" />
            }
          </CollapsibleTrigger>
          <CollapsibleContent>
            <div className="space-y-4">
              {data.policies.map((policy) => (
                <Card key={policy.id} className="p-4">
                  <div className="flex justify-between items-start mb-2">
                    <h3 className="font-semibold">{policy.name}</h3>
                    <Badge variant="outline" className="text-xs">
                      Updated {policy.lastUpdated}
                    </Badge>
                  </div>
                  <p className="text-sm text-muted-foreground line-clamp-3">
                    {policy.content}
                  </p>
                </Card>
              ))}
            </div>
          </CollapsibleContent>
        </Card>
      </Collapsible>

      {/* FAQs */}
      <Collapsible 
        open={openSections.has('faqs')} 
        onOpenChange={() => toggleSection('faqs')}
      >
        <Card className="p-6">
          <CollapsibleTrigger className="flex items-center justify-between w-full text-left mb-4">
            <div className="flex items-center space-x-2">
              <HelpCircle className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-semibold">Brand FAQs ({data.faqs.length})</h2>
            </div>
            {openSections.has('faqs') ? 
              <ChevronUp className="w-5 h-5 text-muted-foreground" /> : 
              <ChevronDown className="w-5 h-5 text-muted-foreground" />
            }
          </CollapsibleTrigger>
          <CollapsibleContent>
            <div className="space-y-4">
              {data.faqs.map((faq) => (
                <Card key={faq.id} className="p-4">
                  <div className="flex justify-between items-start mb-2">
                    <h3 className="font-semibold">{faq.question}</h3>
                    <Badge variant="outline" className="text-xs">
                      {faq.category}
                    </Badge>
                  </div>
                  <p className="text-sm text-muted-foreground">
                    {faq.answer}
                  </p>
                </Card>
              ))}
            </div>
          </CollapsibleContent>
        </Card>
      </Collapsible>

      {/* Social Media & Contact sections continue in similar pattern... */}
      {/* Adding remaining sections for completeness */}

      {/* Social Media */}
      <Collapsible 
        open={openSections.has('social')} 
        onOpenChange={() => toggleSection('social')}
      >
        <Card className="p-6">
          <CollapsibleTrigger className="flex items-center justify-between w-full text-left mb-4">
            <div className="flex items-center space-x-2">
              <Users className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-semibold">Social Media ({data.socialMedia.length})</h2>
            </div>
            {openSections.has('social') ? 
              <ChevronUp className="w-5 h-5 text-muted-foreground" /> : 
              <ChevronDown className="w-5 h-5 text-muted-foreground" />
            }
          </CollapsibleTrigger>
          <CollapsibleContent>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {data.socialMedia.map((social) => (
                <Card key={social.platform} className="p-4">
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="font-semibold">{social.platform}</h3>
                    {social.verified && (
                      <Badge className="bg-success text-success-foreground">Verified</Badge>
                    )}
                  </div>
                  <p className="text-sm text-muted-foreground mb-2">{social.handle}</p>
                  {social.followerCount && (
                    <p className="text-sm font-medium mb-2">
                      {social.followerCount.toLocaleString()} followers
                    </p>
                  )}
                  <Button 
                    variant="outline" 
                    size="sm" 
                    className="w-full"
                    onClick={() => window.open(social.url, '_blank')}
                  >
                    <ExternalLink className="w-4 h-4 mr-2" />
                    Visit
                  </Button>
                </Card>
              ))}
            </div>
          </CollapsibleContent>
        </Card>
      </Collapsible>

      {/* Contact Info */}
      <Collapsible 
        open={openSections.has('contact')} 
        onOpenChange={() => toggleSection('contact')}
      >
        <Card className="p-6">
          <CollapsibleTrigger className="flex items-center justify-between w-full text-left mb-4">
            <div className="flex items-center space-x-2">
              <Mail className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-semibold">Contact Information ({data.contactInfo.length})</h2>
            </div>
            {openSections.has('contact') ? 
              <ChevronUp className="w-5 h-5 text-muted-foreground" /> : 
              <ChevronDown className="w-5 h-5 text-muted-foreground" />
            }
          </CollapsibleTrigger>
          <CollapsibleContent>
            <div className="space-y-4">
              {data.contactInfo.map((contact, index) => (
                <Card key={index} className="p-4">
                  <div className="flex justify-between items-start mb-2">
                    <h3 className="font-semibold capitalize">{contact.label}</h3>
                    <div className="flex space-x-2">
                      <Badge variant="outline" className="text-xs capitalize">
                        {contact.type}
                      </Badge>
                      {contact.primary && (
                        <Badge className="text-xs bg-primary">Primary</Badge>
                      )}
                    </div>
                  </div>
                  <p className="text-sm text-muted-foreground">
                    {contact.value}
                  </p>
                </Card>
              ))}
            </div>
          </CollapsibleContent>
        </Card>
      </Collapsible>

      {/* Brand Information */}
      <Collapsible 
        open={openSections.has('brand')} 
        onOpenChange={() => toggleSection('brand')}
      >
        <Card className="p-6">
          <CollapsibleTrigger className="flex items-center justify-between w-full text-left mb-4">
            <div className="flex items-center space-x-2">
              <Info className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-semibold">Brand Information</h2>
            </div>
            {openSections.has('brand') ? 
              <ChevronUp className="w-5 h-5 text-muted-foreground" /> : 
              <ChevronDown className="w-5 h-5 text-muted-foreground" />
            }
          </CollapsibleTrigger>
          <CollapsibleContent>
            <div className="space-y-4">
              <div>
                <h3 className="font-semibold mb-2">About</h3>
                <p className="text-sm text-muted-foreground">{data.brandInfo.about}</p>
              </div>
              <div>
                <h3 className="font-semibold mb-2">Description</h3>
                <p className="text-sm text-muted-foreground">{data.brandInfo.description}</p>
              </div>
              {data.brandInfo.mission && (
                <div>
                  <h3 className="font-semibold mb-2">Mission</h3>
                  <p className="text-sm text-muted-foreground">{data.brandInfo.mission}</p>
                </div>
              )}
              <div className="grid grid-cols-2 gap-4">
                {data.brandInfo.founded && (
                  <div>
                    <h4 className="font-medium text-sm">Founded</h4>
                    <p className="text-sm text-muted-foreground">{data.brandInfo.founded}</p>
                  </div>
                )}
                {data.brandInfo.headquarters && (
                  <div>
                    <h4 className="font-medium text-sm">Headquarters</h4>
                    <p className="text-sm text-muted-foreground">{data.brandInfo.headquarters}</p>
                  </div>
                )}
              </div>
            </div>
          </CollapsibleContent>
        </Card>
      </Collapsible>

      {/* Important Links */}
      <Collapsible 
        open={openSections.has('links')} 
        onOpenChange={() => toggleSection('links')}
      >
        <Card className="p-6">
          <CollapsibleTrigger className="flex items-center justify-between w-full text-left mb-4">
            <div className="flex items-center space-x-2">
              <ExternalLink className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-semibold">Important Links ({data.importantLinks.length})</h2>
            </div>
            {openSections.has('links') ? 
              <ChevronUp className="w-5 h-5 text-muted-foreground" /> : 
              <ChevronDown className="w-5 h-5 text-muted-foreground" />
            }
          </CollapsibleTrigger>
          <CollapsibleContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {data.importantLinks.map((link) => (
                <Card key={link.id} className="p-4">
                  <div className="flex justify-between items-start mb-2">
                    <h3 className="font-semibold">{link.name}</h3>
                    <Badge variant="outline" className="text-xs">
                      {link.category}
                    </Badge>
                  </div>
                  <p className="text-sm text-muted-foreground mb-3">
                    {link.description}
                  </p>
                  <Button 
                    variant="outline" 
                    size="sm" 
                    className="w-full"
                    onClick={() => window.open(link.url, '_blank')}
                  >
                    <ExternalLink className="w-4 h-4 mr-2" />
                    Visit Link
                  </Button>
                </Card>
              ))}
            </div>
          </CollapsibleContent>
        </Card>
      </Collapsible>
    </div>
  );
};