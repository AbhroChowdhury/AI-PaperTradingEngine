import React, { useState, useEffect } from "react";
import {
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  CircularProgress,
} from "@mui/material";
import { executeTrade, TradeRequest, apiClient } from "../api";

interface TradeFormProps {
  userId: string;
  onTrade: (tradeRequest: TradeRequest) => void;
}

const TradeForm: React.FC<TradeFormProps> = ({ userId, onTrade }) => {
  const [symbol, setSymbol] = useState("");
  const [side, setSide] = useState<"BUY" | "SELL">("BUY");
  const [qty, setQty] = useState("");
  const [livePrice, setLivePrice] = useState<number | null>(null);
  const [isLoadingPrice, setIsLoadingPrice] = useState(false);

  useEffect(() => {
    const fetchPrice = async () => {
      if (symbol.length < 1) {
        setLivePrice(null);
        return;
      }
      setIsLoadingPrice(true);
      try {
        const response = await apiClient.get(`/prices?symbol=${symbol.toUpperCase()}`);
        setLivePrice(response.data.price);
      } catch (error) {
        setLivePrice(null);
        console.error("Could not fetch price for", symbol);
      } finally {
        setIsLoadingPrice(false);
      }
    };

    const debounceTimer = setTimeout(() => {
      fetchPrice();
    }, 500); // Debounce API call

    return () => clearTimeout(debounceTimer);
  }, [symbol]);


  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const tradeRequest: TradeRequest = {
      user_id: userId,
      symbol: symbol.toUpperCase(),
      side,
      qty: parseInt(qty, 10),
    };
    onTrade(tradeRequest);
    setSymbol("");
    setQty("");
    setLivePrice(null);
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h5" gutterBottom>
          Place a Trade
        </Typography>
        <form onSubmit={handleSubmit}>
          <Box sx={{ display: "flex", gap: 2, alignItems: "center", position: 'relative' }}>
            <TextField
              label="Symbol"
              value={symbol}
              onChange={(e) => setSymbol(e.target.value)}
              required
            />
            {isLoadingPrice && <CircularProgress size={20} sx={{ position: 'absolute', left: 160, top: 18 }} />}
            {livePrice && <Typography sx={{ minWidth: '100px' }}>Live Price: ${livePrice.toFixed(2)}</Typography>}
            
            <FormControl sx={{ minWidth: 80 }}>
              <InputLabel>Side</InputLabel>
              <Select
                value={side}
                label="Side"
                onChange={(e) => setSide(e.target.value as "BUY" | "SELL")}
              >
                <MenuItem value="BUY">Buy</MenuItem>
                <MenuItem value="SELL">Sell</MenuItem>
              </Select>
            </FormControl>
            <TextField
              label="Quantity"
              type="number"
              value={qty}
              onChange={(e) => setQty(e.target.value)}
              required
            />
            <Button type="submit" variant="contained" disabled={!livePrice}>
              Execute
            </Button>
          </Box>
        </form>
      </CardContent>
    </Card>
  );
};

export default TradeForm;
