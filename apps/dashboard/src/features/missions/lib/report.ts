export type ReportBlock =
  | { kind: 'heading'; level: 1 | 2 | 3; text: string }
  | { kind: 'list'; items: string[] }
  | { kind: 'paragraph'; text: string }

/**
 * Parses the subset of Markdown produced by mission reports (headings, bullet lists, paragraphs).
 * Text is rendered through React, so report content can never inject markup.
 */
export function parseReport(markdown: string): ReportBlock[] {
  const blocks: ReportBlock[] = []
  for (const rawLine of markdown.split('\n')) {
    const line = rawLine.trim()
    if (!line) continue
    const heading = /^(#{1,3})\s+(.*)$/.exec(line)
    const bullet = /^[-*]\s+(.*)$/.exec(line)
    const previous = blocks.at(-1)
    if (heading?.[1] && heading[2] !== undefined) {
      blocks.push({ kind: 'heading', level: heading[1].length as 1 | 2 | 3, text: heading[2] })
    } else if (bullet?.[1] !== undefined) {
      if (previous?.kind === 'list') previous.items.push(bullet[1])
      else blocks.push({ kind: 'list', items: [bullet[1]] })
    } else {
      blocks.push({ kind: 'paragraph', text: line })
    }
  }
  return blocks
}
