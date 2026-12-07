import type { ReactNode } from 'react'

import { parseReport } from '../../lib/report'

function renderLinks(text: string): ReactNode {
  const parts: ReactNode[] = []
  let offset = 0
  for (const match of text.matchAll(
    /\[([^\]\n]+)\]\((https?:\/\/[^\s<>()]+)\)|(https?:\/\/[^\s<>()]+[^\s<>().,;!?])/g,
  )) {
    const [entire, label, href, url] = match
    parts.push(text.slice(offset, match.index))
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
    offset = match.index + entire.length
  }
  parts.push(text.slice(offset))
  return parts
}

const headingStyles = {
  1: 'text-xl font-semibold',
  2: 'mt-6 text-base font-semibold',
  3: 'mt-4 text-sm font-semibold',
} as const

export function MissionReport({ markdown }: { markdown: string }) {
  return (
    <article className="space-y-3 text-sm leading-relaxed">
      {parseReport(markdown).map((block, index): ReactNode => {
        switch (block.kind) {
          case 'heading': {
            const Heading = `h${block.level + 1}` as 'h2' | 'h3' | 'h4'
            return (
              <Heading key={index} className={headingStyles[block.level]}>
                {renderLinks(block.text)}
              </Heading>
            )
          }
          case 'list':
            return (
              <ul key={index} className="list-disc space-y-1 pl-5 marker:text-muted-foreground">
                {block.items.map((item, itemIndex) => (
                  <li key={itemIndex}>{renderLinks(item)}</li>
                ))}
              </ul>
            )
          case 'paragraph':
            return (
              <p key={index} className="break-words text-muted-foreground">
                {renderLinks(block.text)}
              </p>
            )
        }
      })}
    </article>
  )
}
