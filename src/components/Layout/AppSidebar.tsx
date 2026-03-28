import { useLocation, Link } from 'react-router-dom'
import {
  LayoutDashboard,
  DollarSign,
  Fuel,
  Activity,
  Settings,
  LogOut,
  ChevronDown,
} from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from '@/components/ui/sidebar'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'

const NAV_MAIN = [
  {
    label: 'Overview',
    items: [
      { title: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
    ],
  },
  {
    label: 'Rig Financials',
    items: [
      { title: 'Revenue', path: '/rig-financials/revenue', icon: DollarSign },
      { title: 'Utilization', path: '/rig-financials/utilization', icon: Activity },
      { title: 'NPT Analysis', path: '/rig-financials/npt', icon: Activity },
      { title: 'YTD Summary', path: '/rig-financials/ytd', icon: DollarSign },
    ],
  },
  {
    label: 'Rig Consumption',
    items: [
      { title: 'Fuel', path: '/rig-consumption/fuel', icon: Fuel },
      { title: 'Material', path: '/rig-consumption/material', icon: Fuel },
      { title: 'Maintenance', path: '/rig-consumption/maintenance', icon: Fuel },
    ],
  },
  {
    label: 'Rig Performance',
    items: [
      { title: 'Rig Moves', path: '/rig-performance/rig-moves', icon: Activity },
      { title: 'Well Tracker', path: '/rig-performance/well-tracker', icon: Activity },
    ],
  },
  {
    label: 'Administration',
    items: [
      { title: 'Admin Panel', path: '/admin', icon: Settings },
    ],
  },
] as const

export function AppSidebar() {
  const location = useLocation()
  const { user, logout } = useAuth()
  const initials = user?.email
    ? user.email.substring(0, 2).toUpperCase()
    : 'AB'

  return (
    <Sidebar>
      <SidebarHeader className="border-b px-4 py-3">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-md bg-primary text-primary-foreground text-xs font-bold">
            AE
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-semibold">Abraj Energy</span>
            <span className="text-xs text-muted-foreground">Insight Engine</span>
          </div>
        </div>
      </SidebarHeader>

      <SidebarContent>
        {NAV_MAIN.map((group) => (
          <SidebarGroup key={group.label}>
            <SidebarGroupLabel>{group.label}</SidebarGroupLabel>
            <SidebarGroupContent>
              <SidebarMenu>
                {group.items.map((item) => {
                  const isActive = location.pathname === item.path
                    || location.pathname.startsWith(item.path + '/')
                  return (
                    <SidebarMenuItem key={item.path}>
                      <SidebarMenuButton
                        isActive={isActive}
                        render={<Link to={item.path} />}
                      >
                        <item.icon className="size-4" />
                        <span>{item.title}</span>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                  )
                })}
              </SidebarMenu>
            </SidebarGroupContent>
          </SidebarGroup>
        ))}
      </SidebarContent>

      <SidebarFooter>
        <DropdownMenu>
          <DropdownMenuTrigger
            render={<button className="flex w-full items-center gap-2 rounded-md p-2 text-sm hover:bg-sidebar-accent" />}
          >
            <Avatar className="h-7 w-7">
              <AvatarFallback className="text-xs">{initials}</AvatarFallback>
            </Avatar>
            <div className="flex-1 text-left">
              <p className="text-sm font-medium truncate">{user?.email}</p>
              <p className="text-xs text-muted-foreground truncate">
                {user?.roles[0]}
              </p>
            </div>
            <ChevronDown className="size-4 text-muted-foreground" />
          </DropdownMenuTrigger>
          <DropdownMenuContent align="start" className="w-56">
            <DropdownMenuItem onClick={logout}>
              <LogOut className="mr-2 size-4" />
              Sign out
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </SidebarFooter>
    </Sidebar>
  )
}
