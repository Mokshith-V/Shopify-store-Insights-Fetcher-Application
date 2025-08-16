import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card } from '@/components/ui/card';
import { Search, Globe } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface StoreUrlFormProps {
  onAnalyze: (url: string) => void;
  isLoading: boolean;
}

export const StoreUrlForm = ({ onAnalyze, isLoading }: StoreUrlFormProps) => {
  const [url, setUrl] = useState('');
  const { toast } = useToast();

  const validateUrl = (inputUrl: string): boolean => {
    const urlPattern = /^[a-zA-Z0-9][a-zA-Z0-9-]{1,61}[a-zA-Z0-9]\.co\.[a-z]{2,}$|^[a-zA-Z0-9][a-zA-Z0-9-]{1,61}[a-zA-Z0-9]\.(com|in|org|net)$/;
    return urlPattern.test(inputUrl.toLowerCase()) || inputUrl.includes('myshopify.com');
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!url.trim()) {
      toast({
        title: "URL Required",
        description: "Please enter a Shopify store URL",
        variant: "destructive",
      });
      return;
    }

    if (!validateUrl(url.trim())) {
      toast({
        title: "Invalid URL",
        description: "Please enter a valid store URL (e.g., memy.co.in, store.myshopify.com)",
        variant: "destructive",
      });
      return;
    }

    onAnalyze(url.trim());
  };

  return (
    <div className="w-full max-w-4xl mx-auto">
      <Card className="p-8 bg-gradient-card border-card-border shadow-lg">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-light rounded-full mb-4">
            <Globe className="w-8 h-8 text-primary" />
          </div>
          <h1 className="text-3xl font-bold text-foreground mb-2">
            Shopify Store Insights
          </h1>
          <p className="text-muted-foreground text-lg">
            Analyze any Shopify store to discover products, policies, and brand information
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <label htmlFor="store-url" className="text-sm font-medium text-foreground">
              Store URL
            </label>
            <div className="relative">
              <Input
                id="store-url"
                type="text"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="e.g., memy.co.in or store.myshopify.com"
                className="pl-10 h-12 text-lg border-input-border focus:ring-2 focus:ring-primary focus:border-primary"
                disabled={isLoading}
              />
              <Globe className="absolute left-3 top-1/2 transform -translate-y-1/2 text-muted-foreground w-4 h-4" />
            </div>
            <p className="text-xs text-muted-foreground">
              Enter the domain without "https://" or "www"
            </p>
          </div>

          <Button
            type="submit"
            disabled={isLoading}
            className="w-full h-12 text-lg font-semibold bg-gradient-primary hover:bg-primary-hover transition-all duration-200 transform hover:scale-[1.02] shadow-md"
          >
            {isLoading ? (
              <div className="flex items-center space-x-2">
                <div className="w-5 h-5 border-2 border-primary-foreground border-t-transparent rounded-full animate-spin" />
                <span>Analyzing Store...</span>
              </div>
            ) : (
              <div className="flex items-center space-x-2">
                <Search className="w-5 h-5" />
                <span>Analyze Store</span>
              </div>
            )}
          </Button>
        </form>

        <div className="mt-6 p-4 bg-primary-light rounded-lg">
          <h3 className="text-sm font-semibold text-primary mb-2">What you'll discover:</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs text-primary">
            <div>• Product catalog</div>
            <div>• Store policies</div>
            <div>• Brand information</div>
            <div>• Social media</div>
            <div>• Contact details</div>
            <div>• FAQs</div>
            <div>• Important links</div>
            <div>• Hero products</div>
          </div>
        </div>
      </Card>
    </div>
  );
};