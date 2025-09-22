import React from 'react';
import { Card, CardContent, Typography, Button, Box } from '@mui/material';

interface PortfolioSummaryProps {
  summary: string | null;
  onGenerate: () => void;
  isLoading: boolean;
}

const PortfolioSummary: React.FC<PortfolioSummaryProps> = ({ summary, onGenerate, isLoading }) => {
  return (
    <Card>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Typography variant="h6">AI Portfolio Summary</Typography>
          <Button onClick={onGenerate} disabled={isLoading} variant="outlined">
            {isLoading ? 'Generating...' : 'Generate Summary'}
          </Button>
        </Box>
        <Typography variant="body1" sx={{ mt: 2 }}>
          {summary || 'Click "Generate Summary" to get an AI-powered analysis of your portfolio.'}
        </Typography>
      </CardContent>
    </Card>
  );
};

export default PortfolioSummary;
