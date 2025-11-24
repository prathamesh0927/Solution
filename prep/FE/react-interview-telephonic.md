# REACT & REDUX TELEPHONIC INTERVIEW QUESTIONS (300)
## Point-wise theory for phone interviews | For JS & Angular developers

===============================================================================
SECTION 1: REACT FUNDAMENTALS (Questions 1-50)
===============================================================================

**Q1. What is React and why use it?**
A: 
- JavaScript library for building user interfaces (not a full framework like Angular)
- Created by Facebook, focuses only on view layer
- Key benefits: Component reusability, virtual DOM for performance, unidirectional data flow
- More flexible than Angular but requires additional libraries for routing/state management
- Smaller learning curve, huge ecosystem and community

**Q2. What is JSX?**
A:
- JavaScript XML - syntax extension allowing HTML-like code in JavaScript
- Gets transpiled to React.createElement() calls by Babel
- Similar to Angular templates but embedded in JS files
- Can embed JavaScript expressions using curly braces
- Optional but widely used in React development

**Q3. Explain Virtual DOM and its benefits**
A:
- Lightweight in-memory representation of actual DOM
- How it works: React creates new virtual DOM on state change → compares with previous (diffing) → updates only changed parts in real DOM (reconciliation)
- Benefits: Faster updates, batching changes, cross-platform rendering
- More efficient than Angular's change detection for complex UIs
- Minimizes expensive DOM operations

**Q4. What are React components?**
A:
- Independent, reusable UI building blocks
- Accept inputs (props) and return React elements
- Two types: Functional (modern, preferred) and Class-based (legacy)
- Similar to Angular components but lighter
- Can be nested, composed, and managed independently

**Q5. Functional vs Class components?**
A:
**Functional:**
- Plain JavaScript functions
- Use Hooks for state and lifecycle
- No 'this' keyword complexity
- Better performance, easier to test
- Modern React approach

**Class:**
- ES6 classes extending React.Component
- Use this.state and lifecycle methods
- Required before Hooks (React 16.8)
- Still supported but less common now

**Q6. What are props?**
A:
- Properties passed from parent to child components
- Read-only (immutable) in receiving component
- Enable top-down data flow
- Similar to Angular's @Input()
- Accessed via props.propName

**Q7. What is state in React?**
A:
- Mutable data managed within component
- When state changes, component re-renders
- Local to component (unlike props)
- Use useState Hook in functional components
- Unlike Angular's two-way binding, React uses explicit state updates

**Q8. State vs Props - key differences?**
A:
**Props:**
- Passed from parent
- Immutable
- For component communication
- Like function parameters

**State:**
- Managed internally
- Mutable
- For dynamic component data
- Like local variables
- Triggers re-render when changed

**Q9. What is useState Hook?**
A:
- Adds state capability to functional components
- Returns array: [currentValue, updateFunction]
- Replaces this.state from class components
- Can have multiple useState calls per component
- Updater function can be called with new value or update function

**Q10. What is useEffect Hook?**
A:
- Handles side effects in functional components (API calls, subscriptions, DOM manipulation)
- Runs after render by default
- Takes callback and optional dependency array
- Replaces componentDidMount, componentDidUpdate, componentWillUnmount
- Can return cleanup function

**Q11. React component lifecycle phases?**
A:
Three main phases:
1. **Mounting**: Component created and inserted into DOM
2. **Updating**: Component re-renders due to state/props changes
3. **Unmounting**: Component removed from DOM
- Similar to Angular lifecycle but simpler
- Hooks have replaced most lifecycle methods

**Q12. Main lifecycle methods (Class components)?**
A:
- **componentDidMount**: Runs after first render, for API calls
- **componentDidUpdate**: After updates, receives prevProps and prevState
- **componentWillUnmount**: Before removal, for cleanup
- **shouldComponentUpdate**: Return false to skip render (optimization)
- **getDerivedStateFromProps**: Sync state with props (rarely used)

**Q13. useEffect vs lifecycle methods?**
A:
- useEffect(() => {}, []) = componentDidMount (once on mount)
- useEffect(() => {}) = componentDidUpdate (every render)
- useEffect return function = componentWillUnmount (cleanup)
- Single Hook can replace multiple lifecycle methods
- More intuitive and less boilerplate

**Q14. What are keys in React lists?**
A:
- Special string attributes for list elements
- Help React identify which items changed/added/removed
- Should be stable, unique among siblings
- Similar to Angular's trackBy
- Optimize reconciliation and maintain component state
- Usually use unique IDs from data

**Q15. Why not use array index as key?**
A:
- Causes issues when list items reorder, insert, or delete
- React may incorrectly match components to data
- Leads to state bugs and poor performance
- Index changes when items move
- OK only for static lists that never reorder

**Q16. What is React.Fragment?**
A:
- Groups multiple children without adding extra DOM nodes
- Syntax: <React.Fragment> or shorthand <>
- Similar to Angular's ng-container
- Useful when component must return multiple elements
- Keeps DOM clean without wrapper divs

**Q17. What is prop drilling and solutions?**
A:
**Problem**: Passing props through multiple component layers to reach deeply nested component
**Solutions:**
- Context API for global state
- Redux for complex state management
- Component composition patterns
- Custom Hooks for shared logic
- Similar issue as in Angular, solved with services

**Q18. Controlled vs Uncontrolled components?**
A:
**Controlled:**
- Form input value controlled by React state
- State is "single source of truth"
- Changes via onChange handlers
- Similar to Angular template-driven forms with ngModel
- More control, easier validation

**Uncontrolled:**
- Input stores own state in DOM
- Access via refs
- Simpler for basic forms
- Less React-way but sometimes practical

**Q19. What are refs?**
A:
- Provide direct access to DOM nodes or React elements
- Created with useRef() Hook
- Use cases: Focus management, text selection, animations, third-party DOM libraries
- Similar to Angular's @ViewChild and ElementRef
- Don't trigger re-renders when changed

**Q20. useRef vs useState?**
A:
**useState:**
- Triggers re-render when updated
- For data affecting UI
- Managed state

**useRef:**
- No re-render on update
- Value persists across renders
- For non-UI data (timers, previous values, DOM refs)
- Mutable without causing renders

**Q21. What is forwardRef?**
A:
- Allows components to pass ref to child element
- Wraps component to forward ref attribute
- Useful for component libraries and custom inputs
- Enables parent to access child DOM node
- Common in reusable component design

**Q22. What is children prop?**
A:
- Special prop containing content between component tags
- Enables component composition and reusability
- Similar to Angular's ng-content (content projection)
- Makes components flexible containers
- Core pattern in React composition

**Q23. What are Higher-Order Components (HOC)?**
A:
- Functions that take component and return enhanced component
- Pattern for code reuse and logic abstraction
- Examples: withAuth, withLogging, withRouter
- Similar to Angular decorators at component level
- Mostly replaced by Hooks in modern React

**Q24. HOC vs Hooks?**
A:
**HOCs:**
- Wrap components
- Can cause wrapper hell
- Still useful for class components

**Hooks:**
- Functions used inside components
- Cleaner, no nesting
- Modern approach
- Better composition
- Preferred for new code

**Q25. What is React.memo?**
A:
- Memoizes functional components
- Prevents re-renders if props unchanged (shallow comparison)
- Similar to Angular's OnPush change detection
- Performance optimization technique
- Use for expensive components receiving same props often

**Q26. What is useMemo Hook?**
A:
- Memoizes expensive calculations
- Only recalculates when dependencies change
- Returns cached value
- Performance optimization
- Use for heavy computations, not simple operations

**Q27. What is useCallback Hook?**
A:
- Memoizes callback functions
- Prevents creating new function instances on every render
- Useful when passing callbacks to optimized child components
- Helps prevent unnecessary re-renders
- Works with React.memo for optimization

**Q28. useMemo vs useCallback?**
A:
**useMemo:**
- Memoizes computed *value*
- For expensive calculations
- Returns result of function

**useCallback:**
- Memoizes *function* itself
- For function references
- Prevents child re-renders
- Technically: useCallback(fn, deps) = useMemo(() => fn, deps)

**Q29. What is Context API?**
A:
- Provides way to pass data through component tree without prop drilling
- Has Provider (supplies values) and Consumer (accesses values)
- Similar to Angular's services with dependency injection
- Use for: themes, user data, language settings, global app state
- Can cause performance issues if not optimized properly

**Q30. What is useContext Hook?**
A:
- Consumes context values in functional components
- Simpler than Context.Consumer
- Component subscribes to context and re-renders when value changes
- Returns current context value
- Must be used with Context.Provider somewhere in parent tree

**Q31. What are synthetic events?**
A:
- React's cross-browser wrapper around native browser events
- Consistent interface across all browsers
- Pooled for performance (deprecated in React 17+)
- Same API as native events
- Automatically handled by React

**Q32. Event handling in React vs vanilla JS?**
A:
**Differences:**
- CamelCase naming: onClick not onclick
- Pass functions not strings
- Must call preventDefault() explicitly (can't return false)
- Events delegated to root for performance
- Synthetic events instead of native

**Q33. createElement vs cloneElement?**
A:
**createElement:**
- Creates new React element
- Used internally by JSX
- Takes type, props, children

**cloneElement:**
- Clones existing element and merges props
- Used for advanced composition patterns
- Rarely needed in application code
- Useful for component libraries

**Q34. What are Portals?**
A:
- Render children into DOM node outside parent hierarchy
- Use cases: modals, tooltips, overlays
- Maintains React component tree relationship
- Events bubble through React tree (not DOM tree)
- Different from Angular CDK Portal but similar concept

**Q35. What is StrictMode?**
A:
- Development tool for highlighting potential problems
- Doesn't render visible UI
- Activates additional checks: unsafe lifecycles, legacy APIs, unexpected side effects
- Intentionally double-invokes functions to detect issues
- Only affects development mode
- Similar to Angular's strict mode

**Q36. What is React Suspense?**
A:
- Lets components "wait" for something before rendering
- Shows fallback during loading
- Used with React.lazy for code-splitting
- Works with data fetching libraries
- Declarative loading state handling

**Q37. What is React.lazy?**
A:
- Enables dynamic imports for code-splitting
- Must be used with Suspense
- Loads components on demand
- Reduces initial bundle size
- Similar to Angular's lazy loading routes

**Q38. What is code-splitting?**
A:
- Dividing bundle into smaller chunks loaded on demand
- Improves initial load time
- Implemented via dynamic import(), React.lazy, or bundler config
- Critical for performance in large apps
- Similar to Angular lazy loading modules

**Q39. What are Error Boundaries?**
A:
- Components that catch JavaScript errors in child tree
- Display fallback UI instead of crash
- Use componentDidCatch or getDerivedStateFromError
- Only available in class components (not functional)
- Similar to Angular's global error handlers
- Don't catch errors in: event handlers, async code, SSR, errors in boundary itself

**Q40. What is reconciliation?**
A:
- Algorithm React uses to diff virtual DOM trees
- Determines minimal changes needed to update DOM
- Compares elements by type and key
- Achieves O(n) complexity through heuristics
- More efficient than naive approach (O(n³))
- Core to React's performance

**Q41. What is React Fiber?**
A:
- React's reconciliation engine rewrite (React 16+)
- Enables incremental rendering
- Can pause, resume, prioritize work
- Better error handling
- Enables Concurrent features
- Completely internal, doesn't affect API

**Q42. What is render props pattern?**
A:
- Component with function prop that returns React elements
- Enables code sharing between components
- Alternative to HOCs
- Largely replaced by Hooks
- Still useful for certain scenarios

**Q43. Compound components pattern?**
A:
- Components that work together sharing implicit state
- Examples: Select/Option, Tabs/Tab, Accordion
- Built using Context and composition
- Provides clean, intuitive API
- Similar to Angular component communication patterns

**Q44. What are custom Hooks?**
A:
- JavaScript functions starting with "use" that call other Hooks
- Extract reusable component logic
- Examples: useLocalStorage, useDebounce, useAuth
- Similar to Angular services for component logic
- Must follow Hook rules
- Can call other Hooks

**Q45. Rules of Hooks?**
A:
Two main rules:
1. Only call Hooks at top level (not in loops, conditions, nested functions)
2. Only call from React functional components or custom Hooks

**Why:** React relies on call order to preserve state between renders
**Enforced by:** eslint-plugin-react-hooks

**Q46. Why can't Hooks be called conditionally?**
A:
- React uses call order to match Hooks with state
- Conditional calls change order between renders
- Would break state association and cause bugs
- Solution: Use conditions *inside* Hooks
- Call order must be consistent across renders

**Q47. What is useReducer?**
A:
- Alternative to useState for complex state logic
- Takes reducer function and initial state
- Returns current state and dispatch function
- Similar to Redux pattern but local to component
- Better for: complex logic, multiple sub-values, next state depends on previous

**Q48. useReducer vs useState?**
A:
**useReducer when:**
- Complex state logic
- Multiple related sub-values
- Next state depends on previous
- Multiple update patterns
- Want Redux-style predictability

**useState when:**
- Simple independent values
- Straightforward updates
- No complex logic

**Q49. What is useLayoutEffect?**
A:
- Like useEffect but fires synchronously *before* browser paint
- Blocks visual updates (use sparingly)
- Use for DOM measurements to prevent flicker
- Runs after DOM mutations but before paint
- Generally prefer useEffect unless you see visual problems

**Q50. useEffect vs useLayoutEffect?**
A:
**useEffect:**
- Asynchronous, after paint
- Doesn't block rendering (preferred)
- For most side effects

**useLayoutEffect:**
- Synchronous, before paint
- Blocks rendering
- For DOM measurements, preventing visual flicker
- Similar timing to componentDidMount/Update in classes

===============================================================================
END OF SECTION 1 (Questions 1-50)
===============================================================================

===============================================================================
SECTION 2: REACT HOOKS ADVANCED & CUSTOM HOOKS (Questions 51-80)
===============================================================================

**Q51. How to fetch data with useEffect properly?**
A: **Key Points to Mention:**
- Use useEffect with empty dependency array for initial fetch
- Set three states: data, loading, error
- Create async function inside useEffect (can't make callback itself async)
- Use cleanup flag to prevent memory leaks when component unmounts
- Handle race conditions when userId/query changes rapidly
- **Describe flow:** "I'd create three state variables, then in useEffect define an async function, set a cancelled flag, fetch data in try-catch, check if not cancelled before setting state, and return cleanup function that sets cancelled to true"

**Q52. What is the cleanup function in useEffect?**
A: **How to Explain:**
- Function returned from useEffect
- Runs in two situations: before effect re-runs, and when component unmounts
- Use cases: cancel API requests, clear timers, remove event listeners, unsubscribe from subscriptions
- **Example explanation:** "For event listeners, I'd add the listener in useEffect body, then return a function that removes that same listener - React calls this cleanup before the component unmounts or before running the effect again"

**Q53. Dependency array in useEffect - explain thoroughly**
A: **Three scenarios to describe:**
1. **No array:** "Effect runs after every render - usually a mistake, can cause infinite loops"
2. **Empty array []:** "Effect runs only once on mount, cleanup on unmount - like componentDidMount"
3. **With dependencies [count, name]:** "Effect runs when count or name changes - React does shallow comparison"
- **Common mistake:** Forgetting to include dependencies - ESLint plugin warns about this
- Always include values used inside effect

**Q54. How to prevent infinite loops in useEffect?**
A: **Common causes and solutions:**
- **Problem:** State in dependencies that effect updates
- **Solution 1:** Use functional update - setState(prev => prev + 1) - no need for state in deps
- **Solution 2:** Add conditions before updating state
- **Solution 3:** Don't include setter functions in deps (they're stable)
- **Describe:** "If I need to increment count in useEffect with count in deps, I'd use setCount with function form that receives previous value, so I don't need count in dependency array"

**Q55. What is lazy initial state in useState?**
A: **Concept:**
- Pass function to useState instead of value
- Function only runs once on first render, not every render
- **When to use:** Expensive initialization - reading localStorage, processing data, creating large arrays
- **How to describe:** "Instead of useState(expensiveCalculation()), I'd do useState(() => expensiveCalculation()) - the arrow function only executes once when component mounts, saving performance on every re-render"

**Q56. Can you use async/await with useEffect?**
A: **Important point:**
- Cannot make useEffect callback itself async
- **Solution:** Define async function inside, then call it
- **Reason:** useEffect expects either nothing or cleanup function returned, not Promise
- **Verbal explanation:** "I'd create an async function inside the useEffect body, do my await calls there, then immediately invoke that function. The useEffect callback itself stays synchronous but the inner function can be async"

**Q57. How to handle race conditions in useEffect?**
A: **Problem description:**
- User types quickly, multiple requests fire
- Slower request might return last, overwriting newer results
- **Solution 1:** Boolean flag - set to true in cleanup, check before setState
- **Solution 2:** AbortController - cancel previous fetch when new one starts
- **Explain:** "I'd use a cancelled flag, set it to false initially, check it before updating state, and return cleanup function that sets it true - this prevents old requests from updating state after component unmounts or new effect runs"

**Q58. What is useState updater function?**
A: **Concept:**
- Pass function to setState instead of value
- Function receives previous state as argument
- **When crucial:** Multiple setState calls, async operations, when new state depends on old
- **Example to describe:** "If I call setCount(count + 1) twice, it only adds 1 total because both use same count value. But setCount(prev => prev + 1) twice adds 2, because each gets the actual previous value"

**Q59. Can you have multiple useState calls?**
A: **Best practices:**
- Yes, split independent concerns into separate useState
- Better than single object with all state
- Each can update independently without spreading
- **Exception:** Group related values that always update together
- **For complex state:** Use useReducer instead
- **Explain:** "I'd use separate useState for name, email, age since they're independent, but use single useState for width and height if they always change together"

**Q60. What is useLayoutEffect?**
A: **Key differences from useEffect:**
- Fires synchronously BEFORE browser paint
- useEffect fires asynchronously AFTER paint
- **When to use:** DOM measurements, preventing visual flicker
- **Drawback:** Blocks rendering - use sparingly
- **Explain:** "If I need to measure an element and position a tooltip, useLayoutEffect lets me do it before the screen paints, so user doesn't see the tooltip jump. But it blocks rendering so I only use it when useEffect causes visible problems"

**Q61. What is useImperativeHandle?**
A: **Purpose:**
- Customize what parent can access via ref
- Used with forwardRef
- **Why useful:** Expose specific methods, not entire DOM node
- **Example scenario:** Custom input that only exposes focus() and clear() methods
- **Describe:** "Instead of giving parent full DOM access, I can use useImperativeHandle to return an object with just focus and clear methods - parent can call these but can't manipulate DOM directly, giving me better control"

**Q62. What is useDebugValue?**
A: **Purpose:**
- Display custom label in React DevTools for custom Hooks
- Only for debugging, removed in production
- **When to use:** Complex custom Hooks that are hard to debug
- **Optional formatter:** Can pass second argument for expensive formatting
- **Explain:** "It's purely for development - shows a label next to my custom Hook in DevTools. For useOnlineStatus, I'd show 'Online' or 'Offline' so I can see state at a glance"

**Q63. What is useId Hook (React 18)?**
A: **Purpose:**
- Generate unique IDs for accessibility
- Server-client consistent (important for SSR)
- **Use cases:** Linking labels to inputs, aria attributes
- **Not for:** List keys, CSS selectors
- **Explain:** "It generates unique IDs that match between server and client rendering, preventing hydration errors. I'd use it to connect label htmlFor with input id, and can append suffixes for multiple elements in same component"

**Q64. What is useTransition (React 18)?**
A: **Concept:**
- Mark state updates as non-urgent
- Keeps UI responsive during slow renders
- Returns isPending flag and startTransition function
- **Use case:** Search results, filtering large lists
- **Explain:** "When user types in search, I update input immediately with setState, then wrap the expensive filtering in startTransition - the input stays responsive while results update in background, and I can show spinner using isPending"

**Q65. What is useDeferredValue (React 18)?**
A: **Concept:**
- Defer updating a value to keep UI responsive
- React keeps old value while preparing new value
- **Difference from useTransition:** useTransition wraps setState call, useDeferredValue wraps value itself
- **Explain:** "If I receive searchQuery as prop, I can't use startTransition, so I create deferredQuery with useDeferredValue - the expensive filter operation uses deferred value which lags slightly behind the actual prop, keeping UI responsive"

**Q66. How to create custom Hooks - best practices?**
A: **Guidelines:**
- Must start with "use" prefix
- Can call other Hooks inside
- Extract reusable logic from components
- Follow same Hook rules
- **Common patterns:** API calls, localStorage, event listeners, timers
- **Explain:** "I'd name it useLocalStorage, take key and initial value as parameters, use useState internally to store value, and return array like [value, setValue] similar to useState API - keeps it familiar for other developers"

**Q67. Create useDebounce Hook - explain logic**
A: **Concept:**
- Delay updating value until user stops typing
- **Implementation points:** useState for debounced value, useEffect with setTimeout, cleanup clears timeout
- **Use case:** Search input to avoid API call on every keystroke
- **Explain:** "I'd take value and delay as parameters, store debounced value in state, use useEffect to set timeout that updates debounced value after delay, return cleanup that clears timeout - so if value changes before delay, timeout resets"

**Q68. Create useFetch Hook - explain structure**
A: **State needed:**
- data, loading, error
- **Logic:** useEffect for fetching, cleanup for cancellation, dependency on URL
- **Advanced:** Add refetch function, caching, abort controller
- **Explain:** "I'd return object with data, loading, error states. In useEffect, set loading true, use cancelled flag, fetch in try-catch, check flag before setState, return cleanup setting flag true. Re-fetch when URL changes by putting it in dependencies"

**Q69. What is useReducer - when to use?**
A: **Concept:**
- Alternative to useState for complex state logic
- Takes reducer function and initial state
- Returns state and dispatch function
- **When to use:** Complex state, multiple sub-values, next state depends on previous, Redux-like patterns
- **Explain:** "When I have form with 5 fields and validation errors, useReducer is better than 6 useState calls. I create reducer with cases like SET_FIELD, SET_ERROR, RESET, dispatch actions with type and payload - more organized than multiple setState calls"

**Q70. useReducer vs useState?**
A: **Choose useReducer when:**
- Complex state updates
- Multiple related values
- Multiple ways to update same state
- Next state depends on previous
- Want predictable updates like Redux

**Choose useState when:**
- Simple values
- Independent state
- Straightforward updates

**Q71. Create useToggle Hook - explain**
A: **Simple but useful:**
- Boolean state with toggle function
- Can add setTrue, setFalse helpers
- **Use case:** Modals, dropdowns, accordions
- **Explain:** "Just useState with boolean, return toggle function that uses functional update to flip value - very reusable, I use it for any boolean state that needs toggling"

**Q72. Create useWindowSize Hook - explain**
A: **Concept:**
- Track window dimensions
- **Implementation:** useState for size, useEffect to add resize listener, cleanup removes listener
- **Use case:** Responsive logic in JavaScript
- **Explain:** "Initialize state with current window size, add resize event listener in useEffect that updates state on resize, cleanup removes listener to prevent memory leak. Great for showing mobile vs desktop components"

**Q73. Create usePrevious Hook - explain**
A: **Concept:**
- Store previous value of a variable
- **Implementation:** useRef to store value without re-render, useEffect updates ref after render
- **Key point:** Returns undefined on first render
- **Explain:** "Use ref not state because we don't want re-render. In useEffect, save current value to ref. Return ref.current which is previous value. Useful for comparing current vs previous props or state"

**Q74. Create useInterval Hook - explain**
A: **Challenge:**
- setInterval with Hooks is tricky
- Callback can have stale closures
- **Solution:** Ref for callback, useEffect for interval
- **Explain:** "Save callback in ref so interval always calls latest version. In separate useEffect, set up interval calling ref.current, clear in cleanup. Can pass null as delay to pause interval"

**Q75. Create useOnClickOutside Hook - explain**
A: **Use case:**
- Close dropdown/modal when clicking outside
- **Implementation:** Pass ref of element, handler function, add document listeners, check if click target is inside ref
- **Explain:** "Add mousedown and touchstart listeners to document, in handler check if click target is inside the ref element - if not, call the handler. Remove listeners in cleanup. Common for dropdowns and modals"

**Q76. Create useKeyPress Hook - explain**
A: **Purpose:**
- Track if specific key is pressed
- **Implementation:** Boolean state, keydown sets true, keyup sets false
- **Use case:** Keyboard controls in games, shortcuts
- **Explain:** "Pass target key, track pressed state, add keydown and keyup listeners that check if key matches target, update state accordingly, cleanup removes listeners"

**Q77. Create useMediaQuery Hook - explain**
A: **Purpose:**
- JavaScript version of CSS media queries
- **Implementation:** window.matchMedia API, change event listener
- **Use case:** Conditional rendering based on screen size
- **Explain:** "Create mediaQuery object with window.matchMedia, initialize state with matches property, add change listener that updates state, cleanup removes listener. Returns boolean for responsive logic"

**Q78. What happens calling setState multiple times?**
A: **React 18 behavior:**
- Automatically batches all setState calls
- Works even in async code, timeouts, promises
- Only one re-render at end
- **React 17:** Only batched in event handlers
- **Force separate renders:** Use flushSync (rare need)
- **Explain:** "In React 18, if I call setState three times in succession, React batches them into single re-render for performance. This works everywhere now - in event handlers, timeouts, promises - unlike React 17 which only batched in event handlers"

**Q79. How to share state between components?**
A: **Options based on relationship:**
1. **Sibling components:** Lift state to common parent
2. **Deeply nested:** Context API
3. **Global state:** Redux, Zustand
4. **Shared logic (not state):** Custom Hook
- **Explain:** "For siblings, I move state to parent and pass as props. For components 5 levels deep, Context avoids prop drilling. For truly global state like auth, use Redux. If it's just logic not state, custom Hook works"

**Q80. How does React batching work?**
A: **Batching concept:**
- Groups multiple state updates into single re-render
- Improves performance, prevents unnecessary renders
- **React 18:** Automatic everywhere
- **React 17:** Only in event handlers
- **Mechanism:** React queues updates, processes at end of event
- **Explain:** "React doesn't immediately re-render after each setState. It queues them up and processes batch at end, so three setState calls cause one render not three. React 18 extended this to async code too, not just event handlers"

===============================================================================
END OF SECTION 2 (Questions 51-80)
===============================================================================

===============================================================================
SECTION 3: REACT PATTERNS, PERFORMANCE & ROUTING (Questions 81-100)
===============================================================================

**Q81. What is Context API and how does it work?**
A: **Concept explanation:**
- Provides global state without prop drilling
- Two parts: Provider (supplies value) and Consumer (reads value)
- Similar to Angular services with DI
- **How to describe:** "I create context with createContext, wrap component tree with Provider passing value, then any child component can useContext to access that value without props being passed through every level"
- **Use cases:** Theme, authentication, language settings, user data

**Q82. How to optimize Context to prevent re-renders?**
A: **Problem:**
- All consumers re-render when context value changes
- **Solutions:**
1. Split contexts by concern (UserContext, ThemeContext separate)
2. Memoize context value with useMemo
3. Use multiple small contexts instead of one large
4. Consider state management libraries for complex cases
- **Explain:** "I'd split into UserContext and ThemeContext so theme changes don't re-render components that only need user. Also wrap value in useMemo so it only changes when actual data changes, not on every parent render"

**Q83. What is React Router?**
A: **Purpose:**
- Client-side routing library for React
- Navigate between views without page reload
- **Key concepts:** BrowserRouter, Routes, Route, Link, URL parameters
- Similar to Angular Router
- **Explain:** "Wrap app in BrowserRouter, define Routes with path and element, use Link instead of anchor tags for navigation. Can extract URL params with useParams, navigate programmatically with useNavigate"

**Q84. How to implement protected routes?**
A: **Approach:**
- Wrapper component that checks authentication
- Redirect to login if not authenticated
- **Implementation:** Create PrivateRoute component, check auth status, render children if authenticated else Navigate to login
- **Explain:** "I'd create PrivateRoute wrapper that uses useAuth hook to check if user is logged in. If yes, render the protected component. If no, use Navigate component to redirect to login page. Wrap all protected routes with this component"

**Q85. What is lazy loading and code splitting?**
A: **Concept:**
- Load components only when needed, not upfront
- Reduces initial bundle size
- **Implementation:** React.lazy with dynamic import, wrapped in Suspense
- **Benefits:** Faster initial load, better performance
- **Explain:** "Instead of regular import, use React.lazy with dynamic import function. Wrap route in Suspense with fallback like loading spinner. When user navigates to route, component loads on demand, not during initial page load"

**Q86. What are Error Boundaries?**
A: **Purpose:**
- Catch JavaScript errors in component tree
- Display fallback UI instead of white screen
- **Limitation:** Must be class component, can't be functional
- **Methods:** getDerivedStateFromError (update state), componentDidCatch (log error)
- **Doesn't catch:** Event handler errors, async errors, SSR errors
- **Explain:** "Class component that implements getDerivedStateFromError to set error state and componentDidCatch to log. Wrap risky components in it. If error occurs in children, boundary catches it and shows fallback UI instead of crashing entire app"

**Q87. How to handle forms in React?**
A: **Controlled approach:**
- Form value controlled by React state
- onChange updates state, value prop reads from state
- **Validation:** Check on blur or submit
- **Touched states:** Track which fields user interacted with
- **Explain:** "Each input has value from state and onChange handler that updates state. Track touched state to show errors only after user interacts. On submit, validate all fields, set errors object. This gives full control over form behavior"

**Q88. Popular React form libraries?**
A: **React Hook Form:**
- Performance focused, minimal re-renders
- Uses uncontrolled approach internally
- Built-in validation

**Formik:**
- Declarative, popular, mature
- Higher-level abstraction
- Works with Yup validation

**Explain:** "React Hook Form is newer, faster, less re-renders. Formik is more established with bigger community. For simple forms, React Hook Form. For complex forms with lots of logic, Formik. Both better than managing forms manually"

**Q89. What is PropTypes?**
A: **Purpose:**
- Runtime type checking for props (JavaScript projects)
- Development warnings only
- **Better alternative:** TypeScript
- **Common types:** string, number, bool, func, array, object, oneOf, shape
- **Explain:** "Define propTypes object on component specifying expected type for each prop. Get console warnings if wrong type passed. Also defaultProps for fallback values. Mostly replaced by TypeScript now"

**Q90. React with TypeScript - key points?**
A: **Benefits:**
- Compile-time type safety
- Better IDE autocomplete
- Catch errors before runtime
- **Key types:** React.FC, React.ReactNode, event types, ref types
- **Explain:** "Define interface for props, type function component with React.FC<Props>, type state with useState<Type>, type events like React.ChangeEvent<HTMLInputElement>. Much safer than PropTypes, catches errors in development"

**Q91. What is React.memo?**
A: **Purpose:**
- Memoize functional components
- Skip re-render if props unchanged (shallow comparison)
- **When to use:** Expensive components, pure components receiving same props often
- **Custom comparison:** Can provide second argument for custom logic
- **Explain:** "Wrap component in React.memo, it only re-renders if props changed. Similar to PureComponent for classes or OnPush in Angular. Use for components that render often with same props but are expensive to render"

**Q92. What is useMemo?**
A: **Purpose:**
- Memoize expensive calculations
- Only recalculate when dependencies change
- **When to use:** Heavy computations, creating objects/arrays in render
- **Don't overuse:** Simple calculations don't need it
- **Explain:** "Pass calculation function and dependency array. Returns cached result. If dependencies haven't changed, returns cached value without recalculating. Useful for filtering/sorting large lists"

**Q93. What is useCallback?**
A: **Purpose:**
- Memoize function references
- Prevents creating new function on every render
- **Why matters:** Child components with React.memo re-render if function prop changes
- **Pattern:** Use with React.memo children
- **Explain:** "Returns memoized function that only changes if dependencies change. Important when passing callbacks to optimized children - without useCallback, new function created each render, breaking memoization"

**Q94. useMemo vs useCallback?**
A: **useMemo:**
- Memoizes the VALUE returned by function
- For expensive calculations
- Returns result

**useCallback:**
- Memoizes the FUNCTION itself
- For function references
- Returns function

**Equivalence:** useCallback(fn, deps) = useMemo(() => fn, deps)

**Q95. When to use React.memo?**
A: **Good use cases:**
- Component renders often with same props
- Expensive rendering logic
- Pure presentational components
- Large lists

**Avoid when:**
- Props change frequently
- Component is cheap to render
- Premature optimization
- Using non-primitive props without memoization

**Q96. How to prevent unnecessary re-renders?**
A: **Techniques:**
1. React.memo for components
2. useMemo for values
3. useCallback for functions
4. Move state down (colocate)
5. Split components
6. Children prop pattern
7. Proper key usage in lists

**Explain:** "Profile first to find actual problems. Use React.memo on components that re-render unnecessarily. Memoize expensive calculations. Use useCallback for functions passed to memoized children. Most important: colocate state and split components smartly"

**Q97. What causes unnecessary re-renders?**
A: **Common causes:**
- Parent re-renders (children re-render by default)
- State/props change
- Context value changes
- forceUpdate called
- Inline object/function creation
- Not memoizing expensive computations

**Explain:** "Main culprit is parent re-render cascading down. Also inline objects/functions create new references every render. Context changes re-render all consumers. Profile with React DevTools to identify actual causes"

**Q98. What is code splitting by route?**
A: **Concept:**
- Split bundle by page/route
- Each route loads its code on demand
- **Implementation:** React.lazy per route, Suspense boundary
- **Benefits:** Faster initial load, user only downloads what they navigate to
- **Explain:** "Use React.lazy for each route component. Wrap Routes in Suspense. When user visits home, only home bundle loads. When navigating to dashboard, dashboard bundle loads then. Much faster than loading everything upfront"

**Q99. What is bundle analysis?**
A: **Purpose:**
- Visualize what's in your JavaScript bundle
- Identify large dependencies
- **Tools:** webpack-bundle-analyzer, source-map-explorer
- **Actions:** Remove unused dependencies, use smaller alternatives, code split large libraries
- **Explain:** "Run bundle analyzer to see visual treemap of bundle contents. Might discover large library you barely use. Can replace it with smaller alternative, or code split it to load only when needed"

**Q100. How to reduce bundle size?**
A: **Strategies:**
1. Code splitting with React.lazy
2. Tree shaking (use ES6 imports)
3. Remove unused dependencies
4. Use smaller alternatives (date-fns vs moment)
5. Dynamic imports for heavy libraries
6. Compress with gzip/brotli
7. Use production build

**Explain:** "Start with bundle analysis. Code split routes. Check for heavy unused dependencies. Use named imports for tree shaking. Import heavy libraries dynamically only when needed. Always use production build which minifies code"

===============================================================================
END OF SECTION 3 (Questions 81-100)
===============================================================================

===============================================================================
SECTION 4: PERFORMANCE & SSR (Questions 101-120)
===============================================================================

**Q101. What is Server-Side Rendering (SSR)?**
A: **Concept:**
- React renders on server, sends HTML to client
- Client then hydrates (attaches event handlers)
- **Benefits:** Better SEO, faster first paint, works without JavaScript
- **Drawbacks:** Server load, complexity, can't use browser APIs directly
- **Explain:** "Server runs React, generates HTML string, sends to browser. Browser displays content immediately. React then hydrates by attaching event listeners to existing HTML. Good for SEO and perceived performance"

**Q102. SSR vs Client-Side Rendering (CSR)?**
A: **CSR (typical React):**
- JavaScript loads, then renders UI
- Blank screen initially
- Better for interactive apps

**SSR:**
- HTML sent immediately
- Faster first paint
- Better for SEO, content-heavy sites

**Explain:** "CSR sends minimal HTML, React renders everything client-side - blank screen until JS loads. SSR sends fully rendered HTML - content visible immediately, then React takes over. SSR better for SEO and initial load, CSR better for highly interactive apps"

**Q103. What is hydration?**
A: **Concept:**
- Process of attaching React to server-rendered HTML
- React assumes markup is correct, only attaches event handlers
- **Hydration mismatches:** When server and client render differently
- **Common causes:** Random values, dates, browser-only APIs, incorrect nesting
- **Explain:** "After SSR, browser has HTML but no interactivity. Hydration is React looking at that HTML and attaching event listeners. React doesn't re-render, just makes it interactive. Mismatches cause warnings and bugs"

**Q104. What is Static Site Generation (SSG)?**
A: **Concept:**
- Pre-render pages at build time, not request time
- Generates static HTML files
- Faster than SSR (no server rendering per request)
- **Use case:** Content that doesn't change often - blogs, documentation
- **Tools:** Next.js, Gatsby
- **Explain:** "Build process generates HTML for all pages upfront. When user requests page, server sends pre-generated HTML instantly. Much faster than SSR. Great for content-heavy sites where data doesn't change frequently"

**Q105. What is Incremental Static Regeneration (ISR)?**
A: **Concept (Next.js feature):**
- Update static pages after build without full rebuild
- Re-generate pages on-demand in background
- Best of both: static speed with fresh data
- **Explain:** "Pages are static but can update. First user gets cached page, triggers background rebuild if stale. Next users get updated page. Can set revalidation time like every 60 seconds. Combines static speed with dynamic data"

**Q106. What is React 18 Concurrent Mode?**
A: **Key features:**
- Rendering can be interrupted and resumed
- Prioritize urgent updates over transitions
- Better responsiveness
- **Enables:** useTransition, useDeferredValue, Suspense improvements
- **Explain:** "React can pause rendering to handle urgent updates like user input, then resume. Not all-or-nothing like before. Makes apps feel more responsive. Input stays snappy even during heavy renders"

**Q107. What is Automatic Batching in React 18?**
A: **Improvement:**
- React 17: Only batched in event handlers
- React 18: Batches everywhere - async, promises, timeouts
- Multiple setState calls → single re-render
- **Explain:** "Previously, setState calls in setTimeout weren't batched - caused multiple renders. React 18 batches all setState calls automatically regardless of where they happen. Improves performance without code changes"

**Q108. What is the Profiler in React DevTools?**
A: **Purpose:**
- Measure component render performance
- Shows which components render and how long
- Flame graph visualization
- **Metrics:** Render time, why component rendered
- **Explain:** "Record interactions, see flame graph showing render times. Can identify slow components, unnecessary re-renders. Shows if component rendered due to props/state/parent. Essential for optimization"

**Q109. How to profile production builds?**
A: **Process:**
- Create production build with profiling enabled
- Use React DevTools profiler
- Measures real performance without dev overhead
- **Explain:** "Development builds are slower. For accurate profiling, create production build with profiling flag, serve it, then profile. Gives true picture of production performance"

**Q110. What is list virtualization?**
A: **Concept:**
- Render only visible items in long lists
- Dramatically improves performance
- **Libraries:** react-window, react-virtualized
- **Use case:** 10,000+ item lists
- **Explain:** "Instead of rendering 10,000 DOM nodes, only render what's in viewport - maybe 20 items. As user scrolls, swap out items. User sees full list but DOM only has visible items. Huge performance win"

**Q111. What is the children prop pattern for optimization?**
A: **Concept:**
- Pass expensive components as children
- Children don't re-render when parent state changes
- **Why it works:** Children created in grandparent, not parent
- **Explain:** "If ExpensiveChild is created in parent render, it re-renders when parent does. But if passed as children prop, it's created outside and won't re-render. Parent can have state changes without affecting children"

**Q112. What is state colocation?**
A: **Principle:**
- Keep state as close as possible to where it's used
- Don't lift state higher than necessary
- **Benefits:** Less re-renders, easier to understand, better performance
- **Explain:** "If only one component needs state, keep it there. Don't put everything in App. State in button component that only button uses won't cause other components to re-render. Lift only when multiple components need it"

**Q113. When to lift state up?**
A: **When:**
- Multiple components need same data
- Siblings need to communicate
- Parent needs to coordinate children
- **Balance:** Between accessibility and performance
- **Explain:** "Lift to lowest common ancestor. If two siblings need state, lift to their parent. Don't lift all state to App component - causes everything to re-render. Find the right level"

**Q114. What causes performance issues in React apps?**
A: **Common culprits:**
1. Unnecessary re-renders
2. Large lists without virtualization
3. Heavy computations without useMemo
4. Creating functions/objects in render
5. Not code-splitting
6. Large bundle size
7. Missing keys in lists
- **Explain:** "Profile first to identify actual issues. Usually unnecessary re-renders from parent cascading down. Also inline objects/functions creating new references. Large lists need virtualization. Heavy calculations need memoization"

**Q115. How to debug React performance issues?**
A: **Process:**
1. Use React DevTools Profiler
2. Record user interaction
3. Identify slow components
4. Check why they rendered
5. Apply appropriate fix (memo, useMemo, useCallback)
6. Verify improvement
- **Explain:** "Start with Profiler, record typical user flow, see flame graph. Look for unexpected renders or slow components. Check if they're rendering due to props that didn't actually change. Apply memoization where needed, re-profile to verify"

**Q116. What is React StrictMode double rendering?**
A: **Behavior:**
- In development, intentionally double-invokes functions
- Helps detect side effects and bugs
- **What gets double-invoked:** useState initializer, function components, useEffect, useReducer
- Only in development, not production
- **Explain:** "StrictMode calls components twice to help find bugs. If code has side effects, you'll see them double. Helps ensure functions are pure. Annoying but catches real issues. Only happens in dev mode"

**Q117. What is React.StrictMode useful for?**
A: **Detects:**
- Unsafe lifecycle methods
- Legacy string ref usage
- Unexpected side effects
- Deprecated APIs
- **Explain:** "Wrap app or components in StrictMode for extra checks. Highlights potential problems in console. Prepares codebase for future React versions. No visual UI, purely development aid"

**Q118. What is tree shaking?**
A: **Concept:**
- Remove unused code from bundle
- Works with ES6 import/export
- **Requirement:** Use named imports
- Modern bundlers (Webpack, Vite) do automatically
- **Explain:** "If you import function but never use it, tree shaking removes it from bundle. Only works with ES6 modules. Import lodash whole library adds 70KB, but 'import { map } from lodash-es' only includes map function. Reduces bundle size"

**Q119. What is dynamic import?**
A: **Concept:**
- Load modules on demand using import() function
- Returns Promise
- Enables code splitting
- **Use with:** React.lazy, route-based splitting
- **Explain:** "Regular import loads immediately. Dynamic import loads when called. Can load heavy library only when user clicks button. Syntax: import('./module').then(module => use it). Foundation for React.lazy"

**Q120. What are Web Vitals and how does React affect them?**
A: **Key metrics:**
- **LCP (Largest Contentful Paint):** How fast main content loads
- **FID (First Input Delay):** Responsiveness
- **CLS (Cumulative Layout Shift):** Visual stability
- **How React impacts:** Bundle size affects LCP, concurrent features help FID, proper img dimensions help CLS
- **Explain:** "LCP hurt by large bundles - use code splitting. FID hurt by long tasks - use concurrent features, split work. CLS hurt by images without dimensions - always set width/height. Measure with Lighthouse"

===============================================================================
END OF SECTION 4 (Questions 101-120)
===============================================================================

===============================================================================
SECTION 5: REDUX FUNDAMENTALS (Questions 121-150)
===============================================================================

**Q121. What is Redux?**
A: **Concept:**
- Predictable state container for JavaScript apps
- Centralized state management
- **Not React-specific:** Works with any framework
- **Core principle:** Single source of truth
- **Explain:** "Global state management. Instead of passing props through many levels, store state in one place called store. Any component can access or update it. Makes state predictable and easier to debug"

**Q122. Why use Redux with React?**
A: **Benefits:**
- Centralized state management
- Predictable state updates
- Easier debugging (time-travel)
- Works across components without prop drilling
- **When to use:** Large apps with complex state, shared across many components
- **When not to use:** Simple apps, local component state is sufficient
- **Explain:** "For small apps, Context or useState is enough. For large apps where many components need same data, Redux centralizes it. Can see entire app state in one place, track every change, even replay actions for debugging"

**Q123. Three principles of Redux?**
A: 
1. **Single source of truth:** Entire app state in one store object
2. **State is read-only:** Only way to change state is dispatch action
3. **Changes made with pure functions:** Reducers are pure functions specifying how state transforms

**Explain:** "All state lives in one store. You can't modify state directly - must dispatch action describing what happened. Reducers are pure functions that take old state and action, return new state. Makes state changes predictable and traceable"

**Q124. What is the Redux store?**
A: **Purpose:**
- Holds entire application state tree
- **Methods:** getState() to read, dispatch(action) to update, subscribe(listener) for changes
- Created with createStore (old) or configureStore (Redux Toolkit)
- **Explain:** "Single JavaScript object containing all app state. Think of it as database for frontend. Components connect to it to read state or dispatch actions. Store calls reducers when actions dispatched, updates state, notifies subscribers"

**Q125. What are actions in Redux?**
A: **Definition:**
- Plain JavaScript objects describing what happened
- Must have 'type' property (string)
- Optional 'payload' for data
- **Example:** {type: 'ADD_TODO', payload: {text: 'Buy milk'}}
- **Explain:** "Actions are events. They describe something that happened - user clicked button, API returned data, timer expired. Just plain objects with type and optional payload. Dispatched to store to trigger state changes"

**Q126. What are action creators?**
A: **Purpose:**
- Functions that return action objects
- Encapsulate action creation logic
- Easier to test and maintain
- **Explain:** "Instead of creating action objects everywhere, write function that returns action. Cleaner, reusable. If action structure changes, update in one place. Example: addTodo(text) returns {type: 'ADD_TODO', payload: text}"

**Q127. What are reducers in Redux?**
A: **Definition:**
- Pure functions: (previousState, action) => newState
- Specify how state changes in response to actions
- Must be pure - no mutations, no side effects
- Typically use switch statement for different action types
- **Explain:** "Reducers handle actions and return new state. Take current state and action, return updated state. Must be pure - same inputs always give same output. Never mutate state, always return new object. Switch on action.type to handle different actions"

**Q128. Why must reducers be pure functions?**
A: **Reasons:**
- Predictable behavior - same inputs, same output
- Enables time-travel debugging
- Easier testing
- Allows performance optimizations
- **No side effects:** No API calls, no Date.now(), no mutations
- **Explain:** "Pure functions are predictable and testable. Redux relies on this to compare states, enable time-travel. If reducer had API call, couldn't replay actions reliably. If mutated state, couldn't detect changes. Purity is core to Redux working"

**Q129. How to connect React components to Redux?**
A: **Modern approach (Hooks):**
- useSelector to read state
- useDispatch to dispatch actions
- **Old approach:** connect() HOC with mapStateToProps, mapDispatchToProps
- **Wrap app:** <Provider store={store}> at root
- **Explain:** "Wrap app in Provider passing store. In components, useSelector extracts data from store, useDispatch gets dispatch function. Call dispatch with actions to update state. Components re-render when selected state changes"

**Q130. What is the Provider component?**
A: **Purpose:**
- Makes Redux store available to all components
- From react-redux library
- Wrap root component
- **Explain:** "Provider uses React Context under the hood. Wrap your App component with Provider passing store prop. Now any child component can access store with hooks. Only need one Provider at root"

**Q131. What is useSelector?**
A: **Purpose:**
- Extract data from Redux store state
- Component subscribes and re-renders when selected data changes
- Takes selector function: state => state.someValue
- **Optimization:** Use multiple useSelectors for different slices
- **Explain:** "Call useSelector with function that receives state and returns what you need. Component subscribes to store - when that data changes, component re-renders. Can call multiple times for different data pieces"

**Q132. What is useDispatch?**
A: **Purpose:**
- Returns dispatch function from store
- Use to dispatch actions
- Replaces mapDispatchToProps
- **Explain:** "Get dispatch function with useDispatch(). Call it with action object to update state. Example: dispatch({type: 'INCREMENT'}) or dispatch(incrementAction()). Simple way to send actions to store"

**Q133. What is middleware in Redux?**
A: **Concept:**
- Extension point between dispatching action and reaching reducer
- Can inspect, modify, delay, or dispatch additional actions
- **Use cases:** Logging, crash reporting, async API calls, routing
- **Common middleware:** redux-thunk, redux-saga, redux-logger
- **Explain:** "Middleware sits in middle of dispatch-to-reducer flow. Can log actions, call APIs, delay actions. Lets you do side effects that reducers can't. Applied when creating store"

**Q134. What is redux-thunk?**
A: **Purpose:**
- Middleware for async operations
- Allows action creators to return functions instead of objects
- Functions receive dispatch and getState
- **Use case:** API calls, delayed actions
- **Explain:** "Normally action creators return objects. Thunk lets them return functions. Function receives dispatch, so can dispatch multiple actions or dispatch after async operation. Standard way to handle async in Redux"

**Q135. How does redux-thunk work?**
A: **Mechanism:**
- Checks if action is function
- If yes, calls it with dispatch and getState
- If no, passes to next middleware
- **Example flow:** Dispatch thunk → start loading → API call → dispatch success/failure
- **Explain:** "When you dispatch function, thunk middleware catches it and calls it with dispatch. Inside that function, you can do async work, then dispatch success or error actions. Enables async logic while keeping reducers pure"

**Q136. What is Redux Toolkit (RTK)?**
A: **Purpose:**
- Official, opinionated toolset for efficient Redux development
- Includes: configureStore, createSlice, createAsyncThunk
- **Benefits:** Less boilerplate, built-in best practices, simpler API
- Modern way to write Redux
- **Explain:** "Redux Toolkit is official way to write Redux now. Simplifies setup with configureStore, combines actions/reducers with createSlice, handles async with createAsyncThunk. Much less boilerplate than traditional Redux"

**Q137. What is configureStore?**
A: **Purpose:**
- Simplified store setup from Redux Toolkit
- Automatically configures middleware (thunk by default)
- Enables Redux DevTools automatically
- Combines reducers
- **Explain:** "Replaces createStore with better defaults. Pass object with reducer property. Automatically adds thunk middleware, sets up DevTools, good default options. One-line store creation instead of manual configuration"

**Q138. What is createSlice?**
A: **Purpose:**
- Generates action creators and reducers together
- Eliminates boilerplate
- Uses Immer for immutable updates with mutable syntax
- **Returns:** Object with reducer, actions
- **Explain:** "Creates actions and reducer in one go. Define initialState and reducers object. Redux Toolkit generates action creators automatically and combines into reducer. Uses Immer so you can write state.value += 1 and it handles immutability"

**Q139. How does createSlice reduce boilerplate?**
A: **Traditional Redux:**
- Define action types constants
- Create action creators
- Write reducer with switch statement
- Export separately

**createSlice:**
- Define slice with name, initialState, reducers
- Gets action creators and reducer automatically
- No action type constants needed
- **Explain:** "Traditional Redux needs separate files for types, actions, reducers. createSlice does all in one. Define reducers, get actions automatically. Reducer handles all cases. Reduces hundreds of lines to dozens"

**Q140. What is createAsyncThunk?**
A: **Purpose:**
- Generates thunk for async operations
- Automatically dispatches pending/fulfilled/rejected actions
- **Returns:** Three action types for three states
- **Explain:** "For async operations like API calls, creates thunk that dispatches three actions automatically: pending when starts, fulfilled on success, rejected on error. Handle these in extraReducers in slice. Much cleaner than manual thunk"

**Q141. What are the three states of async operations?**
A: 
1. **Pending:** Request started, loading
2. **Fulfilled:** Request succeeded, data received
3. **Rejected:** Request failed, error occurred

**Explain:** "Every async operation has three states. Start with pending to show spinner. If succeeds, fulfilled with data. If fails, rejected with error. createAsyncThunk dispatches all three automatically"

**Q142. What is extraReducers in createSlice?**
A: **Purpose:**
- Handle actions defined outside the slice
- Commonly used for async thunks
- Can respond to actions from other slices
- **Builder pattern:** Use builder.addCase()
- **Explain:** "Reducers in createSlice handle its own actions. extraReducers handles external actions like from createAsyncThunk or other slices. Use builder.addCase to handle pending/fulfilled/rejected from thunk"

**Q143. What is Immer and how does Redux Toolkit use it?**
A: **Concept:**
- Library for immutable updates with mutable syntax
- Used internally by Redux Toolkit
- "Mutate" draft state, Immer produces immutable update
- **Explain:** "Normally can't mutate state. Immer lets you write state.count++ and handles immutability. Redux Toolkit uses it in createSlice, so reducers can look like mutations but are actually immutable. Makes code much simpler"

**Q144. What are selectors in Redux?**
A: **Purpose:**
- Functions that extract specific data from state
- Encapsulate state shape knowledge
- Can compute derived data
- **Memoization:** Use reselect library
- **Explain:** "Selectors are functions receiving state and returning piece of it. Example: getTodos = state => state.todos. Keeps state shape in one place. If state structure changes, update selector. Components use selector, don't access state directly"

**Q145. What is Reselect?**
A: **Purpose:**
- Library for creating memoized selectors
- Prevents unnecessary recalculations
- **createSelector:** Composes input selectors
- Only recalculates when inputs change
- **Explain:** "Selectors that remember result. If inputs haven't changed, returns cached result without recalculating. Great for expensive computations like filtering/sorting. Created with createSelector taking input selectors and transform function"

**Q146. Why use memoized selectors?**
A: **Benefits:**
- Avoid expensive recalculations
- Prevent unnecessary re-renders
- **Example:** Filtering large list - only recalculate when list or filter changes
- **Explain:** "If selector filters 10,000 items, want to cache result. Without memoization, filters on every component render even if data unchanged. Memoized selector only recalculates when actual inputs change. Big performance improvement"

**Q147. What is Redux DevTools?**
A: **Purpose:**
- Browser extension for debugging Redux apps
- **Features:** Action history, state snapshots, time-travel debugging, action replay, state diffing
- Can skip actions, export/import state
- **Explain:** "See every action dispatched, state before and after. Can jump back and forth through action history. Export state to reproduce bugs. Can skip actions to see app without them. Essential debugging tool"

**Q148. What is time-travel debugging?**
A: **Concept:**
- Move back and forth through action history
- See app state at any point in time
- Possible because all changes go through actions
- **Explain:** "Redux makes state changes explicit via actions. DevTools records all actions. Can click any action to see app at that moment. Can undo/redo actions. Can replay sequence. Makes debugging much easier"

**Q149. How to handle side effects in Redux?**
A: **Options:**
1. **Redux Thunk:** For simple async logic
2. **Redux Saga:** For complex async flows
3. **Redux Observable:** For reactive programming
4. **RTK Query:** For data fetching
- **Keep reducers pure,** handle effects in middleware
- **Explain:** "Reducers must be pure, so side effects go in middleware. Thunk for basic async like API calls. Saga for complex flows like cancellation, debouncing, parallel requests. Observable for streams. RTK Query specifically for data fetching with caching"

**Q150. RTK Query vs React Query?**
A: **RTK Query:**
- Integrated with Redux
- Generates Redux slices automatically
- Good if already using Redux

**React Query:**
- Standalone, not Redux-specific
- More features (offline, optimistic updates, more cache control)
- Simpler if not using Redux

**Explain:** "Both handle data fetching and caching. RTK Query better if already using Redux - integrates smoothly. React Query more full-featured, better for complex data requirements, doesn't require Redux. React Query is more popular but RTK Query convenient for Redux users"

===============================================================================
END OF SECTION 5 (Questions 121-150)
===============================================================================

**PROGRESS: 150/300 questions completed**
**Remaining sections:**
- Redux Advanced & Patterns (151-200)
- React Testing (201-230)
- Best Practices & Architecture (231-260)
- Real-world Scenarios & Troubleshooting (261-300)
