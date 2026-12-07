import type { ReactNode } from 'react'

import { parseReport } from '../../lib/report'

function renderInline(text: string): ReactNode {
  const parts: ReactNode[] = []
  let offset = 0
  for (const match of text.matchAll(
    /\[([^\]\n]+)\]\((https?:\/\/[^\s<>()]+)\)|(https?:\/\/[^\s<>()]+[^\s<>().,;!?])|\*\*([^*\n]+)\*\*/g,
  )) {
    const [entire, label, href, url, strong] = match
    parts.push(text.slice(offset, match.index))
    if (strong !== undefined) {
      parts.push(<strong key={match.index}>{strong}</strong>)
    } else {
      parts.push(
        <a
          key={match.index}
          href={href ?? url}
          target="_blank"
          rel="noopener noreferrer"
          className="text-primary underline underline-offset-2"
        >
          {label ?? url}
        </a>,
      )
    }
    offset = match.index + entire.length
  }
  parts.push(text.slice(offset))
  return parts
}

const headingStyles: Record<number, string> = {
  1: 'text-xl font-semibold',
  2: 'mt-6 text-base font-semibold',
  3: 'mt-4 text-sm font-semibold',
}

export function MissionReport({ markdown }: { markdown: string }) {
  return (
    <article className="space-y-3 text-sm leading-relaxed">
      {parseReport(markdown).map((block, index): ReactNode => {
        switch (block.kind) {
          case 'heading': {
            const Heading = `h${Math.min(block.level + 1, 6)}` as 'h2' | 'h3' | 'h4' | 'h5' | 'h6'
            return (
              <Heading key={index} className={headingStyles[block.level] ?? headingStyles[3]}>
                {renderInline(block.text)}
              </Heading>
            )
          }
          case 'list':
            return (
              <ul key={index} className="list-disc space-y-1 pl-5 marker:text-muted-foreground">
                {block.items.map((item, itemIndex) => (
                  <li key={itemIndex}>{renderInline(item)}</li>
                ))}
              </ul>
            )
          case 'paragraph':
            return (
              <p key={index} className="break-words text-muted-foreground">
                {renderInline(block.text)}
              </p>
            )
        }
      })}
    </article>
  )
}
