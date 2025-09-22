import { useState, useEffect, useCallback } from "react";
import { Container, Typography, Box, Grid } from "@mui/material";
import Portfolio from "./components/Portfolio";
import TradeForm from "./components/TradeForm";
import Advice from "./components/Advice";
import PortfolioSummary from "./components/PortfolioSummary";
import {
  getDemoUser,
  getPortfolio,
  getAdvice,
  getPortfolioSummary,
  User,
  Portfolio as PortfolioData,
  executeTrade,
  TradeRequest,
} from "./api";

function App() {
  const [user, setUser] = useState<User | null>(null);
  const [portfolio, setPortfolio] = useState<PortfolioData | null>(null);
  const [advice, setAdvice] = useState<string | null>(null);
  const [summary, setSummary] = useState<string | null>(null);
  const [isSummaryLoading, setIsSummaryLoading] = useState(false);

  const fetchPortfolio = useCallback(async () => {
    if (user) {
      const portfolioData = await getPortfolio(user.id);
      setPortfolio(portfolioData);
    }
  }, [user]);

  useEffect(() => {
    const init = async () => {
      const userData = await getDemoUser();
      setUser(userData);
    };
    init();
  }, []);

  useEffect(() => {
    if (user) {
      fetchPortfolio();
      // No need to poll as frequently now that market data is live
      const interval = setInterval(fetchPortfolio, 15000); 
      return () => clearInterval(interval);
    }
  }, [user, fetchPortfolio]);

  const handleTrade = async (tradeRequest: TradeRequest) => {
    if (!user) return;
    try {
      const newTrade = await executeTrade({ ...tradeRequest, user_id: user.id });
      await fetchPortfolio(); // Refresh portfolio immediately
      const adviceData = await getAdvice(newTrade.id);
      setAdvice(adviceData.advice);
      // Clear old summary on new trade
      setSummary(null);
    } catch (error) {
      console.error("Trade failed:", error);
    }
  };

  const handleGenerateSummary = async () => {
    if (!user) return;
    setIsSummaryLoading(true);
    try {
      const summaryData = await getPortfolioSummary(user.id);
      setSummary(summaryData.summary);
    } catch (error) {
      console.error("Failed to generate summary:", error);
      setSummary("Could not generate summary at this time.");
    } finally {
      setIsSummaryLoading(false);
    }
  };

  return (
    <Container maxWidth="lg">
      <Box sx={{ my: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          AI Paper Trading Engine
        </Typography>
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Portfolio portfolio={portfolio} />
          </Grid>
           <Grid item xs={12}>
            <PortfolioSummary
              summary={summary}
              onGenerate={handleGenerateSummary}
              isLoading={isSummaryLoading}
            />
          </Grid>
          <Grid item xs={12}>
            {user && <TradeForm userId={user.id} onTrade={handleTrade} />}
          </Grid>
          <Grid item xs={12}>
            <Advice advice={advice} />
          </Grid>
        </Grid>
      </Box>
    </Container>
  );
}

export default App;
