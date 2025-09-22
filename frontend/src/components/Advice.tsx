import React from "react";
import { Card, CardContent, Typography } from "@mui/material";

interface AdviceProps {
  advice: string | null;
}

const Advice: React.FC<AdviceProps> = ({ advice }) => {
  return (
    <Card sx={{ mt: 2 }}>
      <CardContent>
        <Typography variant="h6">AI Trading Advice</Typography>
        <Typography variant="body1">
          {advice || "No advice available. Place a trade to get started."}
        </Typography>
      </CardContent>
    </Card>
  );
};

export default Advice;
