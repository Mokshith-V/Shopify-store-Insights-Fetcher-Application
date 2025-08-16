import { useState } from 'react';
import { AnalysisState } from '@/types/shopify-insights';
import { StoreUrlForm } from './StoreUrlForm';
import { InsightsDashboard } from './InsightsDashboard';
import { useToast } from '@/hooks/use-toast';

export const ShopifyAnalyzer = () => {
  const [analysisState, setAnalysisState] = useState<AnalysisState>({
    isLoading: false,
    data: null,
    error: null
  });
  const { toast } = useToast();

  const analyzeStore = async (url: string) => {
    setAnalysisState({ isLoading: true, data: null, error: null });
    
    try {
      // REAL API CALL TO YOUR PYTHON BACKEND
      const response = await fetch('http://localhost:8000/analyze-store', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ store_url: url })
      });

      // Handle different HTTP status codes
      if (!response.ok) {
        let errorMessage = 'Failed to analyze store';
        
        if (response.status === 404) {
          errorMessage = 'Store not found or unable to access the website. Please check the URL and try again.';
        } else if (response.status === 500) {
          errorMessage = 'Internal server error occurred. Please try again later.';
        } else if (response.status === 400) {
          errorMessage = 'Invalid URL format. Please enter a valid Shopify store URL.';
        } else {
          errorMessage = `Analysis failed with status ${response.status}. Please try again.`;
        }
        
        throw new Error(errorMessage);
      }

      // Parse the JSON response
      const data = await response.json();
      
      // Validate that we received the expected data structure
      if (!data || typeof data !== 'object') {
        throw new Error('Invalid response format from server');
      }

      // Update state with successful data
      setAnalysisState({
        isLoading: false,
        data: data,
        error: null
      });

      // Show success toast
      toast({
        title: "Analysis Complete",
        description: `Successfully analyzed ${data.storeName || 'the store'}. Found ${data.totalProducts || 0} products.`,
      });

    } catch (error) {
      console.error('Store analysis error:', error);
      
      let errorMessage = 'Failed to analyze store';
      
      if (error instanceof Error) {
        errorMessage = error.message;
      } else if (error instanceof TypeError) {
        errorMessage = 'Network error. Please check your internet connection and try again.';
      }

      setAnalysisState({
        isLoading: false,
        data: null,
        error: errorMessage
      });

      // Show error toast
      toast({
        title: "Analysis Failed",
        description: errorMessage,
        variant: "destructive",
      });
    }
  };

  const resetAnalysis = () => {
    setAnalysisState({ isLoading: false, data: null, error: null });
  };

  const handleRetryAnalysis = () => {
    // Clear error state and allow user to try again
    setAnalysisState(prev => ({ ...prev, error: null }));
  };

  return (
    <div className="min-h-screen bg-background py-8 px-4">
      <div className="container mx-auto">
        {!analysisState.data ? (
          <StoreUrlForm 
            onAnalyze={analyzeStore} 
            isLoading={analysisState.isLoading} 
          />
        ) : (
          <InsightsDashboard 
            data={analysisState.data} 
            onNewAnalysis={resetAnalysis} 
          />
        )}

        {/* Error Display */}
        {analysisState.error && (
          <div className="mt-6 p-4 bg-destructive/10 border border-destructive/20 rounded-lg">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <h3 className="font-semibold text-destructive mb-2">Analysis Error</h3>
                <p className="text-sm text-destructive/80 mb-3">{analysisState.error}</p>
                
                {/* Helpful tips */}
                <div className="text-xs text-muted-foreground">
                  <p className="font-medium mb-1">Troubleshooting tips:</p>
                  <ul className="list-disc list-inside space-y-1">
                    <li>Make sure the URL is a valid Shopify store (e.g., memy.co.in)</li>
                    <li>Remove "https://" or "www." from the URL</li>
                    <li>Check your internet connection</li>
                    <li>Try a different store URL</li>
                  </ul>
                </div>
              </div>
              
              {/* Retry button */}
              <button
                onClick={handleRetryAnalysis}
                className="ml-4 px-3 py-1 text-xs bg-destructive text-destructive-foreground rounded hover:bg-destructive/90 transition-colors"
              >
                Try Again
              </button>
            </div>
          </div>
        )}

        {/* Loading State Information */}
        {analysisState.isLoading && (
          <div className="mt-6 p-4 bg-primary/10 border border-primary/20 rounded-lg">
            <div className="flex items-center space-x-3">
              <div className="w-5 h-5 border-2 border-primary border-t-transparent rounded-full animate-spin" />
              <div>
                <h3 className="font-semibold text-primary">Analyzing Store...</h3>
                <p className="text-sm text-muted-foreground">
                  This may take 30-60 seconds. We're extracting products, policies, and brand information.
                </p>
              </div>
            </div>
            
            {/* Progress steps */}
            <div className="mt-4 space-y-2 text-xs text-muted-foreground">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-primary rounded-full animate-pulse" />
                <span>Connecting to store...</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-primary/50 rounded-full" />
                <span>Extracting product catalog...</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-primary/30 rounded-full" />
                <span>Processing with AI...</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-primary/20 rounded-full" />
                <span>Saving to database...</span>
              </div>
            </div>
          </div>
        )}

        {/* Development Helper */}
        {process.env.NODE_ENV === 'development' && (
          <div className="mt-6 p-3 bg-blue-50 border border-blue-200 rounded text-xs text-blue-700">
            <strong>Dev Info:</strong> Backend API: http://localhost:8000 | 
            Frontend: http://localhost:8080 | 
            Status: {analysisState.isLoading ? 'Loading...' : analysisState.data ? 'Success' : 'Ready'}
          </div>
        )}
      </div>
    </div>
  );
};