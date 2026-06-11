"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import Link from "next/link";

export default function CheckoutGuidance() {
  return (
    <div className="mx-auto max-w-3xl px-6 py-12 space-y-8">
      <div>
        <h1 className="text-5xl font-semibold tracking-tighter">Checkout Guidance</h1>
        <p className="mt-2 text-xl text-muted-foreground">You’re almost done. Here’s exactly what to do next.</p>
      </div>

      <Card>
        <CardHeader><CardTitle>1. Verify the details with the carrier</CardTitle></CardHeader>
        <CardContent>
          Open the carrier app or site and confirm the exact promo expiration, trade-in condition requirements, and taxes in your ZIP.
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>2. Gather what you need</CardTitle></CardHeader>
        <CardContent className="space-y-2 text-sm">
          <div>• Government ID (for 55+, military, or first responder verification)</div>
          <div>• Current account number + port-out PIN from your old carrier</div>
          <div>• Photos of trade-in devices (front/back, power on, no major cracks)</div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>3. Lock in the offer</CardTitle></CardHeader>
        <CardContent>
          Start the order online or in-store. Use the exact plan name the Copilot recommended so the credits apply correctly.
        </CardContent>
      </Card>

      <div className="pt-4">
        <Link href="/chat">
          <Button size="lg" variant="outline">Return to Copilot if anything changes</Button>
        </Link>
      </div>
    </div>
  );
}
