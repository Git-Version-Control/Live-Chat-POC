Create a modern, scalable chat support client interface using Next.js 14+ (App Router), TypeScript, Tailwind CSS, and shadcn/ui components. Build a comprehensive UI foundation that supports two primary personas with team-based agent management.

## Core Requirements

### 1. Application Structure & Layout

- **Multi-layout system**: Separate layouts for User Portal and Agent Dashboard
- **Responsive design**: Mobile-first approach with breakpoints for tablet/desktop
- **Theme support**: Light/dark mode toggle with system preference detection
- **Navigation structure**: Intuitive routing between user/agent interfaces
- **Loading states**: Skeleton loaders for all major components
- **Error boundaries**: Graceful error handling with retry mechanisms

### 2. User Persona Interface

#### Chat Interface Components:

- **Chat initiation flow**: Welcome screen → department selection → queue status
- **Message thread**: Real-time message display with typing indicators
- **Message types**: Text, file attachments, images, quick replies, system notifications
- **Chat controls**: Minimize/maximize, end chat, satisfaction rating
- **Queue management**: Position indicator, estimated wait time, queue abandonment option
- **Chat history**: Previous conversation access with search/filter capabilities

#### User Experience Features:

- **Pre-chat form**: Name, email, department, issue category, priority level
- **Proactive chat**: Trigger conditions UI (time on page, exit intent, scroll depth)
- **Offline support**: Contact form when agents unavailable
- **Multi-language**: Language selector with RTL support structure
- **Accessibility**: WCAG 2.1 AA compliance, keyboard navigation, screen reader support

### 3. Agent Dashboard Interface

#### Main Dashboard Layout:

- **Sidebar navigation**: Active chats, team queues, knowledge base, settings
- **Multi-chat workspace**: Tabbed interface for handling multiple conversations
- **Real-time notifications**: New chat alerts, message sounds, browser notifications
- **Agent status controls**: Available/busy/away/offline with custom status messages
- **Performance metrics**: Response times, resolution rates, customer satisfaction

#### Team Management System:

- **Team selector**: Dropdown/switcher for agents in multiple teams
- **Team-specific queues**: Separate chat queues per team (Sales, Support, Technical)
- **Skill-based routing**: Agent expertise tags and automatic assignment logic UI
- **Team collaboration**: Internal notes, chat transfer interface, supervisor escalation
- **Workload distribution**: Visual indicators for agent capacity and queue balance

#### Chat Management Features:

- **Chat assignment**: Auto-assignment vs manual pickup interfaces
- **Customer context panel**: Previous interactions, purchase history, account details placeholder
- **Quick responses**: Canned messages, snippets library, macro shortcuts
- **File sharing**: Drag-and-drop file upload, image preview, document viewer
- **Chat actions**: Transfer, escalate, schedule callback, create ticket

### 4. Advanced UI Components

#### Real-time Features:

- **Live typing indicators**: Show when user/agent is typing
- **Read receipts**: Message delivery and read status
- **Connection status**: Online/offline indicators with reconnection handling
- **Presence system**: Agent availability across teams

#### Communication Tools:

- **Rich text editor**: Formatting options, emoji picker, mention system
- **Screen sharing**: Integration placeholder for co-browsing tools
- **Video/audio call**: WebRTC integration preparation
- **Chat ratings**: Star ratings, feedback forms, CSAT surveys

#### Analytics & Reporting UI:

- **Real-time dashboard**: Active chats, queue length, response times
- **Performance charts**: Daily/weekly/monthly metrics visualization
- **Export functionality**: Chat transcripts, reports, analytics data
- **Filter systems**: Date ranges, teams, agents, chat types

### 5. Technical Architecture Considerations

#### State Management Structure:

- **Chat state**: Message history, participant info, chat metadata
- **User state**: Authentication, preferences, session data
- **Agent state**: Status, active chats, team assignments, notifications
- **Team state**: Member lists, queue management, routing rules

#### Integration Readiness:

- **API integration points**: Clearly defined props/hooks for backend connectivity
- **WebSocket preparation**: Real-time event handling structure
- **Authentication flows**: Login/logout, session management, role-based access
- **Third-party integration**: CRM connections, ticketing systems, analytics tools

#### Performance Optimizations:

- **Virtualized scrolling**: For long chat histories and large chat lists
- **Lazy loading**: Component-level and route-level code splitting
- **Caching strategy**: Message caching, user session persistence
- **Offline capabilities**: Service worker preparation for PWA functionality

### 6. Specific shadcn/ui Components to Utilize

- **Dialog/Modal**: Chat windows, settings panels, confirmation dialogs
- **Sheet**: Sliding panels for customer info, chat history
- **Tabs**: Multi-chat interface, dashboard sections
- **Badge**: Unread counts, status indicators, team labels
- **Avatar**: User/agent profile pictures with fallbacks
- **Toast**: Notifications, success/error messages
- **Command**: Quick actions, search functionality
- **Popover**: Quick actions menu, emoji picker
- **Progress**: File upload, typing indicators
- **Alert**: System notifications, error states

### 7. Responsive Breakpoint Strategy

- **Mobile (< 768px)**: Single-column layout, bottom sheet chat interface
- **Tablet (768px - 1024px)**: Sidebar navigation, split-view chat
- **Desktop (> 1024px)**: Full multi-panel interface, multiple simultaneous chats

### 8. Accessibility & UX Requirements

- **Keyboard shortcuts**: Alt+1 for new chat, Escape to close, arrow navigation
- **Screen reader support**: Proper ARIA labels, live regions for new messages
- **Color contrast**: Minimum 4.5:1 ratio, colorblind-friendly palette
- **Focus management**: Logical tab order, visible focus indicators
- **Reduced motion**: Respect user preferences for animations

### 9. Data Structure Preparation

Create TypeScript interfaces for:

- **Chat entities**: Message, Conversation, Participant, Team, Agent
- **API responses**: Standardized response formats for backend integration
- **State objects**: Normalized data structures for efficient updates
- **Event types**: WebSocket message types, user actions, system events

### 10. Future-Proofing Considerations

- **Plugin architecture**: Extensible component system for future features
- **Theming system**: Custom CSS variables for white-label customization
- **Internationalization**: Translation key structure, date/time formatting
- **Analytics hooks**: Event tracking preparation for user behavior analysis

## Deliverable Structure

Provide a complete Next.js application with:

1. **Component library**: Reusable chat components with proper TypeScript definitions
2. **Layout system**: Responsive layouts for both user and agent interfaces
3. **Routing structure**: App router configuration with proper middleware
4. **Mock data**: Sample data structures for development and testing
5. **Integration hooks**: Custom hooks ready for backend API connections
6. **Documentation**: Component usage examples and integration guidelines

Focus on creating a visually polished, highly functional UI that serves as a solid foundation for backend integration while covering all major use cases for a production-ready chat support system.
