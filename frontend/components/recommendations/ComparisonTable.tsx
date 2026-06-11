"use client";

import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../ui/Table";
import { Badge } from "../ui/Badge";

interface Props {
  comparison: any;
}

export function ComparisonTable({ comparison }: Props) {
  if (!comparison || !comparison.rows) {
    return <div className="text-muted-foreground">No comparison data available.</div>;
  }

  return (
    <div className="overflow-x-auto rounded-2xl border">
      <Table className="comparison-table min-w-[720px]">
        <TableHeader>
          <TableRow>
            <TableHead>Plan</TableHead>
            {comparison.dimensions?.map((dim: string, i: number) => (
              <TableHead key={i}>{dim}</TableHead>
            ))}
            <TableHead>Effective Monthly (after credits)</TableHead>
            <TableHead>Source</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {comparison.rows.map((row: any, idx: number) => (
            <TableRow key={idx}>
              <TableCell className="font-medium">{row.name}</TableCell>
              {comparison.dimensions?.map((dim: string, i: number) => (
                <TableCell key={i}>{row[dim.toLowerCase().replace(/\s+/g, "_")] ?? row[dim] ?? "—"}</TableCell>
              ))}
              <TableCell className="font-semibold tabular-nums">
                {row.effective_monthly_after_credits ? `$${row.effective_monthly_after_credits}` : "—"}
              </TableCell>
              <TableCell>
                {row.source_url ? (
                  <a href={row.source_url} target="_blank" rel="noopener noreferrer" className="underline text-primary">
                    View source
                  </a>
                ) : row.as_of ? row.as_of : "—"}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
      {comparison.overall_recommendation && (
        <div className="p-4 text-sm border-t bg-muted/30">
          <span className="font-medium">Agent verdict:</span> {comparison.overall_recommendation}
        </div>
      )}
      <div className="p-3 text-[10px] text-amber-700 bg-amber-50 border-t">
        Always verify final pricing and credits on the carrier site. Data as of latest check.
      </div>
    </div>
  );
}
