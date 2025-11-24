# TOP 50 REACT & REDUX INTERVIEW QUESTIONS
## Most Important Questions - Verbal Explanation Format

---

## 🔥 TOP 20 - ABSOLUTELY CRITICAL

**1. What is React and why use it?**
"React is a JavaScript library for building UIs using components. Key advantages: component reusability, virtual DOM for performance, unidirectional data flow, huge ecosystem. Unlike Angular which is a full framework, React focuses only on the view layer."

**2. What is Virtual DOM and how it works?**
"Virtual DOM is in-memory representation of real DOM. On state change, React creates new virtual DOM, compares with previous one using diffing, updates only changed parts in real DOM. This is much faster than full DOM updates."

**3. State vs Props - explain the difference**
"Props are passed from parent, read-only, like function arguments. State is managed within component, mutable, triggers re-render when changed. Props flow down, state is private to component."

**4. What is useState Hook?**
"Adds state to functional components. Returns current value and update function. Calling update function triggers re-render. Replaced the need for class components just to have state."

**5. What is useEffect Hook?**
"Handles side effects - API calls, subscriptions, timers. Runs after render. Takes callback and dependency array to control when it runs. Can return cleanup function that runs before unmount or before re-running."

**6. Explain useEffect dependency array**
"Controls when effect runs: No array = every render, Empty array = once on mount, With values = when those values change. Critical for preventing infinite loops and optimizing performance."

**7. What are keys in lists?**
"Help React identify which items changed/added/removed. Should be stable, unique IDs from data. Never use array index if list can reorder - causes bugs. Keys optimize reconciliation."

**8. What is reconciliation?**
"Algorithm comparing old and new virtual DOM trees. Compares elements by type and key. Same type = update attributes, different type = rebuild subtree. Achieves O(n) complexity."

**9. What is Context API?**
"Shares data across component tree without prop drilling. Create context, provide value at parent level, consume with useContext. Like Angular's dependency injection for component data."

**10. What is useReducer?**
"Alternative to useState for complex state. Works like Redux - reducer function takes state and action, returns new state. Get state and dispatch. Use for complex state or when next state depends on previous."

**11. Rules of Hooks?**
"Two rules: Only call at top level (not in loops/conditions). Only call from React functions. Ensures Hooks called in same order every render which React relies on."

**12. What is React.memo?**
"Memoizes functional components. Prevents re-renders if props unchanged via shallow comparison. Like PureComponent. Use for expensive components rendering often with same props."

**13. What is useMemo?**
"Memoizes expensive calculations. Only recalculates when dependencies change. Returns cached value otherwise. Use for heavy computations like filtering large arrays."

**14. What is useCallback?**
"Memoizes function references. Prevents creating new function every render. Important when passing callbacks to memoized children. Function version of useMemo."

**15. What is prop drilling and solutions?**
"Passing props through many levels to reach nested component. Solutions: Context API for sharing data, Redux for global state, component composition patterns."

**16. Controlled vs Uncontrolled components?**
"Controlled: value from state, updates via onChange, full control. Uncontrolled: DOM manages state, access via refs, simpler for basic forms."

**17. What are refs and when to use?**
"Direct access to DOM nodes. Created with useRef. Use for focus, text selection, animations, third-party libraries. Don't cause re-renders when updated."

**18. What is lazy loading and code splitting?**
"Dividing bundle into chunks loaded on demand. React.lazy with dynamic imports. Wrap in Suspense. Dramatically reduces initial load time."

**19. What are Error Boundaries?**
"Catch JavaScript errors in child tree, display fallback UI. Must be class components using getDerivedStateFromError or componentDidCatch. Don't catch event handler or async errors."

**20. What causes re-renders?**
"State changes, props changes, parent re-renders cascading to children, context value changes. Common issue: parent causing all children to re-render unnecessarily."

---

## ⭐ TOP 21-35 - VERY IMPORTANT

**21. How to prevent unnecessary re-renders?**
"React.memo for components, useMemo for calculations, useCallback for functions. Colocate state. Split components. Avoid inline objects/functions. Profile first with DevTools."

**22. What is Redux and when to use?**
"Centralized state management. All state in one store. Can't modify directly, only via actions. Use for large apps with shared state across many components."

**23. Three principles of Redux?**
"Single source of truth - one store. State is read-only - change via actions. Changes with pure functions - reducers are pure."

**24. What is Redux Toolkit?**
"Official modern Redux. configureStore for setup, createSlice for actions/reducers, createAsyncThunk for async. Uses Immer internally. Much less boilerplate."

**25. What is middleware in Redux?**
"Sits between dispatch and reducer. Can inspect, modify, delay actions, dispatch additional actions. Used for logging, API calls, error reporting. Redux-thunk and Redux-saga common."

**26. What is redux-thunk?**
"Middleware allowing action creators to return functions instead of objects. Function receives dispatch and getState. Standard way for async logic in Redux."

**27. What is createSlice?**
"Generates action creators and reducer together. Define name, initialState, reducers. Auto-creates actions. Uses Immer for immutable updates with mutable syntax."

**28. What is Server-Side Rendering?**
"React runs on server, generates HTML, sends to browser. Browser displays immediately, React hydrates with event listeners. Better SEO, faster first paint."

**29. What is React Router?**
"Standard routing library. BrowserRouter wrapper, Routes with paths, Link for navigation. useParams for URL params, useNavigate for programmatic navigation."

**30. What is useContext?**
"Consumes context values. Pass context object, returns current value from nearest Provider. Component subscribes and re-renders when value changes."

**31. What is useLayoutEffect?**
"Like useEffect but fires synchronously before browser paint. Use for DOM measurements to prevent flicker. Blocks rendering so use sparingly."

**32. Custom Hooks best practices?**
"Must start with 'use'. Can call other Hooks. Extract reusable logic. Return values/functions/objects as needed. Examples: useLocalStorage, useFetch, useDebounce."

**33. What is hydration?**
"React attaching to server-rendered HTML. Adds event listeners to existing HTML. Assumes markup matches. Mismatch when server/client render differently causes warnings/bugs."

**34. What is createAsyncThunk?**
"Generates thunk for async operations. Auto-dispatches pending/fulfilled/rejected actions. Handle in extraReducers. Much cleaner than manual thunks."

**35. What are selectors in Redux?**
"Functions extracting data from state. Encapsulate state shape. Can compute derived data. Use reselect for memoized selectors that cache results."

---

## 📌 TOP 36-50 - IMPORTANT

**36. What is useTransition (React 18)?**
"Marks updates as non-urgent transitions. Returns isPending and startTransition. Urgent updates immediate, transition updates can be interrupted. Keeps UI responsive during heavy renders."

**37. What is Suspense?**
"Lets components wait before rendering, shows fallback during loading. Used with React.lazy for code splitting. React 18 improved for data fetching."

**38. What is forwardRef?**
"Allows component to pass ref to child element. Wraps component, takes props and ref. Useful for custom inputs or component libraries."

**39. Component composition?**
"Building complex UIs from simpler components. React favors composition over inheritance. Patterns: containment, specialization, children prop."

**40. Higher-Order Components (HOC)?**
"Functions taking component, returning enhanced component. For code reuse and logic abstraction. Mostly replaced by Hooks but still useful."

**41. Time-travel debugging?**
"Redux DevTools feature. Move through action history. See app state at any point. Undo/redo actions. Possible because Redux tracks all changes via actions."

**42. What is Reselect?**
"Creates memoized selectors. Cache results, only recalculate when inputs change. Use createSelector with input selectors and transform. Crucial for expensive operations."

**43. Protected routes implementation?**
"Wrapper checking authentication. If authenticated render children, else redirect to login. Can check permissions for role-based access."

**44. What is Immer?**
"Library for immutable updates with mutable syntax. Redux Toolkit uses it in createSlice. Write state.count++, Immer handles immutability."

**45. State colocation?**
"Keep state close to where it's used. Don't lift higher than necessary. Limits re-render scope, easier to understand, better performance."

**46. Automatic batching (React 18)?**
"All setState calls batch into single re-render. Works everywhere - event handlers, async, promises. Before only in event handlers. Improves performance automatically."

**47. What is list virtualization?**
"Only render visible items in long lists. Libraries: react-window, react-virtualized. Render 20 items instead of 10,000. Huge performance improvement."

**48. Bundle analysis?**
"Visualize bundle contents. Tools: webpack-bundle-analyzer. Identify large dependencies. Replace or code split them. Essential for optimization."

**49. Tree shaking?**
"Removes unused code from bundle. Works with ES6 modules. Use named imports. Modern bundlers do automatically. Dramatically reduces bundle size."

**50. What is extraReducers?**
"In createSlice, handles external actions like from createAsyncThunk or other slices. Use builder.addCase. Common: handle pending/fulfilled/rejected from async thunks."

---

## 🎯 INTERVIEW TIPS

**Opening Strategy:**
- Give clear, concise definition first
- Mention key benefit or use case
- Have specific example ready if asked

**Phone Interview Focus:**
- Explain concepts verbally without relying on code
- Use analogies (props like function parameters, state like local variables)
- Compare to Angular features when relevant

**If Asked to Elaborate:**
- Start simple, then go deeper
- Mention common pitfalls or mistakes
- Reference real-world scenarios

**Common Follow-ups to Prepare:**
- "When would you use X over Y?"
- "What problems does this solve?"
- "Can you give an example?"
- "What are the performance implications?"
