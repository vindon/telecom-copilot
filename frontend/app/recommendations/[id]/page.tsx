"use client";

import { useParams } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import Link from "next/link";

export default function RecommendationDetail() {
  const params = useParams<{ id: string }>();

  return (
    <div className="mx-auto max-w-3xl px-6 py-12">
      <Card>
        <CardHeader>
          <CardTitle>Recommendation Detail — {params.id}</CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          <p className="text-muted-foreground">
            This page would display the full structured recommendation, device financing math, exact bill credit schedule, 
            coverage map for your ZIP, eligibility checklist, and one-click actions to start activation or schedule a human advisor call.
          </p>

          <div className="flex gap-3">
            <Link href="/checkout">
              <Button size="lg">Continue to Checkout Guidance</Button>
            </Link>
            <Link href="/chat">
              <Button size="lg" variant="outline">Ask the Copilot more questions</Button>
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
