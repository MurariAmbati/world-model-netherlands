"use client"

import * as React from "react"
import clsx from 'clsx'

interface NavButton {
  className?: string
  children: React.ReactNode
  variant?: 'default' | 'outline'
  onClick?: () => void
}

const Button: React.FC<NavButton> = ({
  className,
  children,
  variant = 'default',
  onClick
}) => {
  return (
    <button
      onClick={onClick}
      className={clsx(
        'inline-flex items-center justify-center rounded-md text-sm font-medium transition-colors',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2',
        'disabled:pointer-events-none disabled:opacity-50',
        'h-10 px-4 py-2',
        variant === 'default' && [
          'bg-black text-white hover:bg-black/90',
          'dark:bg-white dark:text-black dark:hover:bg-white/90'
        ],
        variant === 'outline' && [
          'border border-current',
          'hover:bg-black/10 dark:hover:bg-white/10'
        ],
        className
      )}
    >
      {children}
    </button>
  )
}

interface NavItem {
  to?: string
  text: string
  items?: {
    icon?: {
      dark: string
      light: string
    }
    text: string
    description?: string
    to: string
  }[]
}

interface HeaderProps {
  className?: string
  theme?: 'light' | 'dark'
  isSticky?: boolean
  isStickyOverlay?: boolean
  withBorder?: boolean
  logo?: React.ReactNode
  menuItems?: NavItem[]
  onThemeChange?: () => void
  rightContent?: React.ReactNode
}

const ChevronIcon = () => (
  <svg
    width="10"
    height="6"
    viewBox="0 0 10 6"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    className="w-2.5 opacity-60 [&_path]:stroke-2"
  >
    <path d="M1 1L5 5L9 1" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
)

const NavigationItem: React.FC<{
  to?: string;
  text: string;
  items?: NavItem['items'];
  isDarkTheme?: boolean
}> = ({ to, text, items, isDarkTheme }) => {
  const [isOpen, setIsOpen] = React.useState(false)
  const ref = React.useRef<HTMLLIElement>(null)

  React.useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (ref.current && !ref.current.contains(event.target as Node)) {
        setIsOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  if (to) {
    return (
      <li>
        <a
          className={clsx(
            'flex items-center gap-x-1 whitespace-pre text-sm',
            isDarkTheme ? 'text-white' : 'text-black dark:text-white'
          )}
          href={to}
        >
          {text}
        </a>
      </li>
    )
  }

  return (
    <li ref={ref} className="relative [perspective:2000px]">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={clsx(
          'flex items-center gap-x-1 whitespace-pre text-sm',
          isDarkTheme ? 'text-white' : 'text-black dark:text-white'
        )}
      >
        {text}
        {items?.length && (
          <svg
            width="10"
            height="6"
            viewBox="0 0 10 6"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            className={clsx('w-2.5 opacity-60 transition-transform duration-200', isOpen && 'rotate-180')}
          >
            <path d="M1 1L5 5L9 1" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        )}
      </button>
      {items?.length && (
        <div
          className={clsx(
            'absolute -left-5 top-full w-[300px] pt-3',
            'origin-top-left transition-[opacity,transform] duration-200',
            isOpen
              ? 'pointer-events-auto visible opacity-100 [transform:none]'
              : 'pointer-events-none opacity-0 [transform:rotateX(-12deg)_scale(0.9)]'
          )}
        >
          <ul
            className={clsx(
              'relative flex min-w-[248px] flex-col gap-y-0.5 rounded-[14px] border p-2.5',
              'dark:border-[#16181D] dark:bg-[#0B0C0F] dark:shadow-[0px_14px_20px_0px_rgba(0,0,0,.5)]',
              isDarkTheme
                ? 'border-[#16181D] bg-[#0B0C0F] shadow-[0px_14px_20px_0px_rgba(0,0,0,.5)]'
                : 'border-gray-200 bg-white shadow-[0px_14px_20px_0px_rgba(0,0,0,.1)]'
            )}
          >
            {items.map(({ text, description, to }, index) => (
              <li key={index}>
                <a
                  className={clsx(
                    'group/link relative flex items-center overflow-hidden whitespace-nowrap rounded-[14px] p-2',
                    'before:absolute before:inset-0 before:z-10 before:opacity-0 before:transition-opacity before:duration-200 hover:before:opacity-100',
                    isDarkTheme
                      ? 'text-white before:bg-[#16181D]'
                      : 'text-black before:bg-[#f5f5f5]'
                  )}
                  href={to}
                  onClick={() => setIsOpen(false)}
                >
                  <div className="relative z-10">
                    <span className="block text-sm font-medium">{text}</span>
                    {description && (
                      <span
                        className={clsx(
                          'mt-0.5 block text-sm',
                          isDarkTheme ? 'text-gray-400' : 'text-gray-500'
                        )}
                      >
                        {description}
                      </span>
                    )}
                  </div>
                </a>
              </li>
            ))}
          </ul>
        </div>
      )}
    </li>
  )
}

const Navigation: React.FC<{ isDarkTheme?: boolean; items: NavItem[] }> = ({ isDarkTheme, items }) => (
  <nav className="hidden md:block">
    <ul className="flex gap-x-10 xl:gap-x-8 [@media(max-width:1070px)]:gap-x-6">
      {items.map((item, index) => (
        <NavigationItem key={index} {...item} isDarkTheme={isDarkTheme} />
      ))}
    </ul>
  </nav>
)

const MobileMenuButton: React.FC<{ onClick: () => void; isDarkTheme?: boolean; isOpen?: boolean }> = ({
  onClick,
  isDarkTheme,
  isOpen,
}) => (
  <button
    className={clsx(
      'md:hidden',
      'relative h-8 w-8',
      isDarkTheme ? 'text-white' : 'text-black dark:text-white'
    )}
    onClick={onClick}
  >
    <span className={clsx(
      "absolute left-1/2 block h-0.5 w-5 -translate-x-1/2 rounded-full bg-current transition-transform duration-200",
      isOpen ? "top-1/2 -translate-y-1/2 rotate-45" : "top-1/2 -translate-y-1.5"
    )} />
    <span className={clsx(
      "absolute left-1/2 top-1/2 block h-0.5 w-5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-current transition-opacity duration-200",
      isOpen && "opacity-0"
    )} />
    <span className={clsx(
      "absolute left-1/2 block h-0.5 w-5 -translate-x-1/2 rounded-full bg-current transition-transform duration-200",
      isOpen ? "top-1/2 -translate-y-1/2 -rotate-45" : "top-1/2 translate-y-1"
    )} />
  </button>
)

const MobileMenu: React.FC<{ isOpen: boolean; isDarkTheme?: boolean; items: NavItem[] }> = ({
  isOpen,
  isDarkTheme,
  items,
}) => (
  <div
    className={clsx(
      'md:hidden overflow-hidden transition-all duration-300',
      isOpen ? 'max-h-[500px] opacity-100' : 'max-h-0 opacity-0'
    )}
  >
    <nav className="px-5 pb-4">
      <ul className="flex flex-col gap-y-2">
        {items.map(({ to, text, items: subItems }, index) => (
          <li key={index} className="border-b border-gray-100 dark:border-gray-800 pb-2">
            {to ? (
              <a
                href={to}
                className={clsx(
                  'block py-2 text-sm font-medium',
                  isDarkTheme ? 'text-white' : 'text-black dark:text-white'
                )}
              >
                {text}
              </a>
            ) : (
              <>
                <span className={clsx(
                  'block py-2 text-sm font-medium',
                  isDarkTheme ? 'text-white' : 'text-black dark:text-white'
                )}>
                  {text}
                </span>
                {subItems && subItems.length > 0 && (
                  <ul className="pl-4 flex flex-col gap-y-1">
                    {subItems.map((subItem, subIndex) => (
                      <li key={subIndex}>
                        <a
                          href={subItem.to}
                          className={clsx(
                            'block py-1.5 text-sm',
                            isDarkTheme ? 'text-gray-400' : 'text-gray-600 dark:text-gray-400'
                          )}
                        >
                          {subItem.text}
                        </a>
                      </li>
                    ))}
                  </ul>
                )}
              </>
            )}
          </li>
        ))}
      </ul>
    </nav>
  </div>
)

export const Header: React.FC<HeaderProps> = ({
  className,
  theme = 'light',
  isSticky = false,
  isStickyOverlay = false,
  withBorder = false,
  logo,
  menuItems = [],
  onThemeChange,
  rightContent,
}) => {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = React.useState(false)
  const isDarkTheme = theme === 'dark'

  return (
    <header
      className={clsx(
        'relative z-40 w-full',
        isSticky && 'sticky top-0',
        isStickyOverlay && 'bg-white/80 backdrop-blur-md dark:bg-[#0B0C0F]/80',
        withBorder && 'border-b border-gray-200 dark:border-[#16181D]',
        className
      )}
    >
      <div className="mx-auto max-w-[1760px] px-5 py-4">
        <div className="flex items-center justify-between">
          {logo}
          <Navigation isDarkTheme={isDarkTheme} items={menuItems} />
          <div className="flex items-center gap-x-6">
            {rightContent}
            {onThemeChange && (
              <Button
                variant="default"
                onClick={onThemeChange}
              >
                {isDarkTheme ? 'Light' : 'Dark'}
              </Button>
            )}
            <MobileMenuButton
              isDarkTheme={isDarkTheme}
              isOpen={isMobileMenuOpen}
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
            />
          </div>
        </div>
      </div>
      <MobileMenu isOpen={isMobileMenuOpen} isDarkTheme={isDarkTheme} items={menuItems} />
    </header>
  )
}

export { Button }
export default Header
