# REACT & REDUX INTERVIEW QUESTIONS (300 Total)

## For developers with JavaScript and Angular background

===============================================================================
SECTION 1: REACT BASICS (Questions 1-50)
===============================================================================

Q1. What is React and why use it over Angular?
A: React is a JavaScript library (not a framework) for building UIs, created by Facebook. Unlike Angular which is a complete framework, React focuses only on the view layer. Key differences: React uses JSX and virtual DOM vs Angular's templates and real DOM; React has one-way data flow vs Angular's two-way binding; React requires additional libraries for routing/state (like React Router, Redux) while Angular has them built-in. React is more flexible and has a smaller learning curve.

Q2. What is JSX?
A: JSX is JavaScript XML - a syntax extension that allows you to write HTML-like code in JavaScript. It's similar to Angular templates but embedded directly in JS. JSX gets transpiled to React.createElement() calls by Babel. Example: `<div>Hello</div>` becomes `React.createElement('div', null, 'Hello')`. You can embed JS expressions using curly braces: `{variable}`.

Q3. Explain the Virtual DOM and how it differs from Angular's approach?
A: Virtual DOM is a lightweight copy of the actual DOM kept in memory. When state changes, React creates a new virtual DOM, compares it with the previous one (diffing), then updates only the changed parts in the real DOM (reconciliation). This is different from Angular's change detection which checks all bindings. Virtual DOM approach is generally more efficient for complex UIs.

Q4. What are React components?
A: Components are independent, reusable UI pieces that accept inputs (props) and return React elements. Similar to Angular components but simpler. Two types: Functional (recommended, just JavaScript functions) and Class-based (legacy, using ES6 classes). Components can be nested, managed, and composed to build complex UIs.

Q5. Difference between Functional and Class components?
A: **Functional**: Plain JavaScript functions that return JSX. Simpler, no `this` keyword, can use Hooks for state/lifecycle. **Class**: ES6 classes extending React.Component, use `this.state` and lifecycle methods. Before Hooks (React 16.8), only classes could have state. Now, functional components with Hooks are preferred.

Q6. What are props in React?
A: Props (properties) are read-only inputs passed from parent to child components, enabling top-down data flow. Similar to Angular's `@Input()`. Accessed as `props.propName` in functional components or `this.props.propName` in class components. Props are immutable within the receiving component.

Q7. What is state in React?
A: State is mutable data managed within a component. When state changes, the component re-renders. Use `useState` Hook in functional components or `this.state`/`this.setState()` in class components. Unlike Angular's two-way binding, React uses explicit state updates.

Q8. Key differences between state and props?
A: **Props**: Passed from parent, immutable, used for component communication, like function parameters. **State**: Managed internally, mutable, for dynamic data that changes over time, like local variables. Props flow down, state is private to component.

Q9. What is the useState Hook?
A: useState is a Hook that adds state to functional components. Returns an array: [currentValue, updateFunction]. Example: `const [count, setCount] = useState(0);`. Call `setCount(1)` to update. This replaces `this.state` and `this.setState()` from class components.

Q10. What is the useEffect Hook?
A: useEffect performs side effects in functional components - data fetching, subscriptions, DOM manipulation. Runs after render. Takes a callback and optional dependency array. Replaces componentDidMount, componentDidUpdate, and componentWillUnmount. Example: `useEffect(() => { /* effect */ return () => { /* cleanup */ }; }, [dependencies]);`

Q11. Explain React component lifecycle phases?
A: Three phases: **Mounting** (component created and inserted into DOM), **Updating** (re-renders due to state/props changes), **Unmounting** (component removed from DOM). Similar to Angular lifecycle hooks but simpler.

Q12. What are the main lifecycle methods in class components?
A: **componentDidMount()**: After first render, for API calls. **componentDidUpdate(prevProps, prevState)**: After updates. **componentWillUnmount()**: Before removal, for cleanup. **shouldComponentUpdate()**: Return false to skip render (optimization). **getDerivedStateFromProps()**: Sync state with props.

Q13. How does useEffect relate to lifecycle methods?
A: useEffect combines three lifecycle methods: `useEffect(() => {}, [])` = componentDidMount (runs once). `useEffect(() => {})` = componentDidUpdate (runs on every render). Return cleanup function = componentWillUnmount.

Q14. What are keys in React lists and why are they important?
A: Keys are special string attributes for list items that help React identify which items changed, were added, or removed. Should be stable and unique among siblings. Similar to Angular's `trackBy`. Keys optimize reconciliation performance and maintain component state correctly.

Q15. Why shouldn't you use array index as key?
A: Using index can cause issues when items are reordered, inserted, or deleted. React may incorrectly match components to data, leading to state bugs and poor performance. If the list is static and never reordered, index is acceptable, but prefer unique IDs.

Q16. What is React.Fragment?
A: Fragment lets you group multiple children without adding extra DOM nodes. Useful when a component must return multiple elements. Syntax: `<React.Fragment>` or shorthand `<>`. Similar to Angular's `ng-container`.

Q17. What is prop drilling and how to avoid it?
A: Prop drilling is passing props through multiple component layers to reach deeply nested components. Makes code brittle and hard to maintain. Solutions: Context API (like Angular services), Redux for global state, or component composition patterns.

Q18. What are controlled components?
A: Form inputs whose value is controlled by React state. State becomes the "single source of truth". Changes handled via onChange events. Example: `<input value={value} onChange={e => setValue(e.target.value)} />`. Similar to Angular's template-driven forms with ngModel.

Q19. What are uncontrolled components?
A: Form inputs that store their own state internally in the DOM. Access values using refs instead of state. Simpler for basic forms. Example: `const ref = useRef(); <input ref={ref} />; // Access: ref.current.value`. Similar to Angular's ViewChild for form elements.

Q20. What are refs in React?
A: Refs provide direct access to DOM nodes or React elements. Created with `useRef()` Hook or `React.createRef()`. Use cases: managing focus, text selection, triggering animations, integrating third-party DOM libraries. Similar to Angular's `@ViewChild` and `ElementRef`.

Q21. Difference between useRef and useState?
A: **useState**: Triggers re-render when updated, for UI-affecting data. **useRef**: Doesn't cause re-render, value persists across renders, for non-UI data (timers, previous values, DOM references). Use useState for what users see, useRef for everything else.

Q22. What is forwardRef?
A: forwardRef allows components to pass a ref to a child element. Wraps a component to forward the ref attribute. Useful for component libraries and custom inputs. Example: `const Input = forwardRef((props, ref) => <input ref={ref} {...props} />);`

Q23. What is the children prop?
A: children prop contains content between component's opening/closing tags. Enables component composition and reusability. Example: `<Card>{children}</Card>` then use as `<Card><p>Content</p></Card>`. Similar to Angular's content projection with `ng-content`.

Q24. What are Higher-Order Components (HOC)?
A: HOCs are functions that take a component and return a new enhanced component. Used for code reuse, logic abstraction, props manipulation. Example: `withAuth`, `withLogging`. Similar pattern to Angular decorators but at component level. Mostly replaced by Hooks now.

Q25. HOC vs Hooks - which to use?
A: Hooks are the modern approach - simpler, avoid "wrapper hell", no extra components in tree. HOCs still useful for class components or when you need to wrap multiple components with same logic. If using functional components, prefer custom Hooks.

Q26. What is React.memo?
A: React.memo is a higher-order component that memoizes functional components. Prevents re-renders if props haven't changed (shallow comparison). Similar to Angular's OnPush change detection strategy. Use for expensive components that receive the same props often.

Q27. What is useMemo Hook?
A: useMemo memoizes expensive calculations. Only recalculates when dependencies change. Returns cached value. Example: `const expensive = useMemo(() => calculateValue(a, b), [a, b]);`. Use for heavy computations, not simple operations.

Q28. What is useCallback Hook?
A: useCallback returns a memoized callback function. Prevents creating new function instances on every render. Useful when passing callbacks to optimized child components. Example: `const onClick = useCallback(() => doSomething(a), [a]);`

Q29. useMemo vs useCallback - when to use each?
A: **useMemo**: Memoizes computed _value_, `useMemo(() => value, deps)`. For expensive calculations. **useCallback**: Memoizes _function_, `useCallback(fn, deps)`. For preventing child re-renders. Technically, `useCallback(fn, deps)` equals `useMemo(() => fn, deps)`.

Q30. What is the Context API?
A: Context provides a way to share data across the component tree without prop drilling. Has Provider (supplies values) and Consumer (accesses values). Similar to Angular's services with dependency injection. Use for themes, user info, language preferences - data needed by many components.

Q31. What is useContext Hook?
A: useContext is a Hook to consume context values in functional components. Simpler than Context.Consumer. Example: `const theme = useContext(ThemeContext);`. Component subscribes to context and re-renders when context value changes.

Q32. What are synthetic events in React?
A: Synthetic events are React's cross-browser wrapper around native browser events. They have the same interface as native events but work consistently across all browsers. Event pooling was used for performance (deprecated in React 17+).

Q33. How does event handling differ from vanilla JS?
A: React uses camelCase (onClick not onclick), you pass functions not strings, must call preventDefault() explicitly (can't return false), events are delegated to root element (React 17+) for performance.

Q34. createElement vs cloneElement?
A: **createElement**: Creates new React element from type, props, children. Used internally by JSX. **cloneElement**: Clones existing element and merges new props. Used for advanced component composition patterns. Rarely needed in application code.

Q35. What are Portals in React?
A: Portals render children into a DOM node outside the parent component's hierarchy. Useful for modals, tooltips, overlays that need to break out of container styling/overflow. `ReactDOM.createPortal(child, domNode)`. Different from Angular's CDK Portal but similar concept.

Q36. What is StrictMode?
A: StrictMode is a development tool highlighting potential problems. Doesn't render visible UI. Activates checks: unsafe lifecycles, legacy APIs, unexpected side effects. Intentionally double-invokes functions to detect issues. Similar to Angular's strict mode in templates.

Q37. What is React Suspense?
A: Suspense lets components "wait" for something before rendering, showing a fallback during loading. Used with React.lazy for code-splitting and with data fetching libraries. Syntax: `<Suspense fallback={<Loading />}><Component /></Suspense>`.

Q38. What is React.lazy?
A: React.lazy enables dynamic imports for code-splitting. Renders dynamically imported component like a regular component. Must be used with Suspense. Example: `const Component = React.lazy(() => import('./Component'));`. Similar to Angular's lazy loading routes.

Q39. What is code-splitting?
A: Code-splitting divides your bundle into smaller chunks loaded on demand. Improves initial load time by loading only necessary code first. Implemented via dynamic import(), React.lazy, or bundler config. Similar to Angular's lazy loading modules.

Q40. What are Error Boundaries?
A: Error Boundaries catch JavaScript errors in child component tree, log them, and display fallback UI. Use componentDidCatch or getDerivedStateFromError lifecycle methods. Only available in class components, not functional. Similar to Angular's global error handlers.

Q41. How to handle errors in functional components?
A: Functional components can't be Error Boundaries directly. Wrap them with a class-based Error Boundary or use react-error-boundary library. For data fetching errors, use try-catch in useEffect. For event handler errors, use try-catch directly.

Q42. What is reconciliation in React?
A: Reconciliation is the algorithm React uses to diff two virtual DOM trees and determine minimal changes needed. Compares elements by type and key. Makes assumptions to achieve O(n) complexity instead of O(n³). More efficient than Angular's change detection for complex UIs.

Q43. What is React Fiber architecture?
A: Fiber is React's reconciliation engine rewrite (React 16+). Enables incremental rendering - splitting work into chunks, pausing/resuming, prioritizing updates. Provides better error handling and enables Concurrent features. Completely internal, doesn't affect your code.

Q44. What is the render props pattern?
A: Pattern where a component takes a function prop that returns React elements. Enables code sharing between components. Example: `<DataProvider render={data => <View data={data} />} />`. Largely replaced by Hooks but still useful for class components.

Q45. Compound components pattern?
A: Pattern where components work together sharing implicit state. Example: `<Select><Option /></Select>`, `<Tabs><Tab /></Tabs>`. Built using Context and component composition. Provides clean API for related components. Similar to Angular's component communication patterns.

Q46. What are custom Hooks?
A: Custom Hooks are JavaScript functions starting with "use" that can call other Hooks. Extract reusable component logic. Example: useLocalStorage, useDebounce, useAuth. Similar to Angular's custom services but for component logic. Must follow Hook rules.

Q47. What are the Rules of Hooks?
A: 1) Only call Hooks at the top level - not inside loops, conditions, or nested functions. 2) Only call Hooks from React functional components or custom Hooks. These rules ensure Hooks are called in the same order every render, which React relies on.

Q48. Why can't Hooks be called conditionally?
A: React relies on the order of Hook calls to preserve state between renders. Conditional calls would change the order, breaking state association and causing bugs. Instead, use conditions _inside_ Hooks: `useEffect(() => { if (condition) {...} }, [condition]);`

Q49. What is useReducer Hook?
A: useReducer is an alternative to useState for complex state logic. Takes a reducer function (state, action) => newState and initial state. Returns current state and dispatch function. Similar to Redux pattern but local to component. Better than useState for related state values.

Q50. When to use useReducer vs useState?
A: **useReducer**: Complex state logic, multiple sub-values, next state depends on previous, multiple ways to update state, testing requires dispatch logic isolation. **useState**: Simple independent values, straightforward updates. If you find yourself doing `setState` multiple times, consider useReducer.

===============================================================================
END OF SECTION 1 (Questions 1-50)
===============================================================================

===============================================================================
SECTION 2: REACT HOOKS DEEP DIVE (Questions 51-80)
===============================================================================

Q51. How to fetch data with useEffect? Show best practices.
A: Handle cleanup to prevent memory leaks and race conditions:

```javascript
function UserProfile({ userId }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchUser() {
      try {
        setLoading(true);
        const response = await fetch(`/api/users/${userId}`);
        const data = await response.json();
        if (!cancelled) {
          setUser(data);
          setError(null);
        }
      } catch (err) {
        if (!cancelled) setError(err.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    fetchUser();
    return () => {
      cancelled = true;
    };
  }, [userId]);

  if (loading) return <Spinner />;
  if (error) return <Error message={error} />;
  return <div>{user.name}</div>;
}
```

Q52. What is the cleanup function in useEffect?
A: Returns before re-run and on unmount. Use for cleanup:

```javascript
useEffect(() => {
  const handleResize = () => setWidth(window.innerWidth);
  window.addEventListener('resize', handleResize);
  return () => window.removeEventListener('resize', handleResize);
}, []);

// Timer cleanup
useEffect(() => {
  const timer = setTimeout(() => console.log('Done'), 1000);
  return () => clearTimeout(timer);
}, []);
```

Q53. Explain the dependency array in useEffect.
A: Controls when effect runs:

```javascript
// No array - runs every render (usually wrong)
useEffect(() => {});

// Empty array - runs once on mount
useEffect(() => {}, []);

// With deps - runs when deps change
useEffect(() => {}, [count, name]);
```

Q54. How to avoid infinite loops with useEffect?
A: Don't update state that's in dependencies without condition:

```javascript
// ❌ Infinite loop
useEffect(() => {
  setCount(count + 1);
}, [count]);

// ✅ Functional update
useEffect(() => {
  setCount((prev) => prev + 1);
}, []);
```

Q55. What is lazy initial state in useState?
A: Pass function for expensive initialization:

```javascript
// ❌ Runs every render
const [value, setValue] = useState(expensive());

// ✅ Runs once
const [value, setValue] = useState(() => expensive());

// Example
const [todos, setTodos] = useState(() => {
  const saved = localStorage.getItem('todos');
  return saved ? JSON.parse(saved) : [];
});
```

Q56. Can you use async functions with useEffect?
A: Define async function inside, don't make callback async:

```javascript
// ❌ Wrong
useEffect(async () => {
  const data = await fetch();
}, []);

// ✅ Correct
useEffect(() => {
  async function fetchData() {
    const data = await fetch('/api');
    setData(data);
  }
  fetchData();
}, []);
```

Q57. What is useLayoutEffect and when to use it?
A: Fires synchronously before paint. Use for DOM measurements:

```javascript
// useEffect: async, after paint
// useLayoutEffect: sync, before paint (blocks rendering)

function Tooltip() {
  const [position, setPosition] = useState({ top: 0, left: 0 });

  useLayoutEffect(() => {
    const rect = targetRef.current.getBoundingClientRect();
    setPosition({ top: rect.bottom, left: rect.left });
  }, []); // Prevents flicker

  return <div style={position}>Tooltip</div>;
}
```

Q58. What is useImperativeHandle?
A: Customizes ref value exposed to parent:

```javascript
const FancyInput = forwardRef((props, ref) => {
  const inputRef = useRef();

  useImperativeHandle(ref, () => ({
    focus: () => inputRef.current.focus(),
    clear: () => {
      inputRef.current.value = '';
    },
  }));

  return <input ref={inputRef} />;
});

// Parent can only call focus() and clear()
```

Q59. What is useDebugValue?
A: Shows label in React DevTools for custom Hooks:

```javascript
function useOnlineStatus() {
  const [isOnline, setIsOnline] = useState(true);
  useDebugValue(isOnline ? 'Online' : 'Offline');
  return isOnline;
}
```

Q60. What is useId Hook (React 18)?
A: Generates unique IDs for accessibility:

```javascript
function InputField({ label }) {
  const id = useId();
  return (
    <>
      <label htmlFor={id}>{label}</label>
      <input id={id} />
    </>
  );
}
```

Q61. Create a custom useLocalStorage Hook.
A:

```javascript
function useLocalStorage(key, initialValue) {
  const [value, setValue] = useState(() => {
    const item = localStorage.getItem(key);
    return item ? JSON.parse(item) : initialValue;
  });

  const setStoredValue = (newValue) => {
    setValue(newValue);
    localStorage.setItem(key, JSON.stringify(newValue));
  };

  return [value, setStoredValue];
}

// Usage
const [name, setName] = useLocalStorage('name', 'Guest');
```

Q62. Create a useDebounce Hook.
A:

```javascript
function useDebounce(value, delay) {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const handler = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(handler);
  }, [value, delay]);

  return debouncedValue;
}

// Usage for search
function SearchBar() {
  const [term, setTerm] = useState('');
  const debouncedTerm = useDebounce(term, 500);

  useEffect(() => {
    if (debouncedTerm) searchAPI(debouncedTerm);
  }, [debouncedTerm]);
}
```

Q63. Create a useFetch Hook with loading/error states.
A:

```javascript
function useFetch(url) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchData() {
      try {
        setLoading(true);
        const response = await fetch(url);
        const json = await response.json();
        if (!cancelled) {
          setData(json);
          setError(null);
        }
      } catch (err) {
        if (!cancelled) setError(err.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    fetchData();
    return () => {
      cancelled = true;
    };
  }, [url]);

  return { data, loading, error };
}

// Usage
const { data, loading, error } = useFetch('/api/users');
```

Q64. What is useReducer and when to use it?
A: Alternative to useState for complex state logic:

```javascript
const initialState = { count: 0 };

function reducer(state, action) {
  switch (action.type) {
    case 'increment':
      return { count: state.count + 1 };
    case 'decrement':
      return { count: state.count - 1 };
    case 'reset':
      return initialState;
    default:
      throw new Error();
  }
}

function Counter() {
  const [state, dispatch] = useReducer(reducer, initialState);

  return (
    <>
      Count: {state.count}
      <button onClick={() => dispatch({ type: 'increment' })}>+</button>
      <button onClick={() => dispatch({ type: 'decrement' })}>-</button>
      <button onClick={() => dispatch({ type: 'reset' })}>Reset</button>
    </>
  );
}

// Use useReducer when:
// - Complex state logic
// - Next state depends on previous
// - Multiple sub-values
```

Q65. useReducer vs useState - when to use each?
A:
**useState**: Simple independent values

```javascript
const [name, setName] = useState('');
const [age, setAge] = useState(0);
```

**useReducer**: Complex related state, multiple update patterns

```javascript
const [state, dispatch] = useReducer(reducer, {
  name: '',
  age: 0,
  email: '',
  errors: {},
});
```

Q66. Create a form with useReducer.
A:

```javascript
const initialState = {
  name: '',
  email: '',
  password: '',
  errors: {},
};

function formReducer(state, action) {
  switch (action.type) {
    case 'SET_FIELD':
      return {
        ...state,
        [action.field]: action.value,
        errors: { ...state.errors, [action.field]: null },
      };
    case 'SET_ERROR':
      return {
        ...state,
        errors: { ...state.errors, ...action.errors },
      };
    case 'RESET':
      return initialState;
    default:
      return state;
  }
}

function RegistrationForm() {
  const [state, dispatch] = useReducer(formReducer, initialState);

  const handleChange = (field) => (e) => {
    dispatch({
      type: 'SET_FIELD',
      field,
      value: e.target.value,
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Validate and submit
  };

  return (
    <form onSubmit={handleSubmit}>
      <input value={state.name} onChange={handleChange('name')} />
      <input value={state.email} onChange={handleChange('email')} />
      <input value={state.password} onChange={handleChange('password')} />
      <button type="submit">Register</button>
    </form>
  );
}
```

Q67. What is useTransition (React 18)?
A: Marks state updates as non-urgent (transitions):

```javascript
function SearchResults() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [isPending, startTransition] = useTransition();

  const handleChange = (e) => {
    setQuery(e.target.value); // Urgent: update input immediately

    startTransition(() => {
      // Non-urgent: can be interrupted
      setResults(expensiveFilter(e.target.value));
    });
  };

  return (
    <>
      <input value={query} onChange={handleChange} />
      {isPending && <Spinner />}
      {results.map((r) => (
        <div key={r.id}>{r.name}</div>
      ))}
    </>
  );
}
```

Q68. What is useDeferredValue (React 18)?
A: Defers updating a value to keep UI responsive:

```javascript
function ProductList({ searchQuery }) {
  const deferredQuery = useDeferredValue(searchQuery);
  const products = useMemo(
    () => filterProducts(deferredQuery),
    [deferredQuery]
  );

  return (
    <>
      {products.map((p) => (
        <Product key={p.id} {...p} />
      ))}
    </>
  );
}
```

Q69. Create a useToggle custom Hook.
A:

```javascript
function useToggle(initialValue = false) {
  const [value, setValue] = useState(initialValue);
  const toggle = useCallback(() => setValue((v) => !v), []);
  return [value, toggle];
}

// Usage
function Modal() {
  const [isOpen, toggle] = useToggle();

  return (
    <>
      <button onClick={toggle}>Toggle</button>
      {isOpen && <div>Modal content</div>}
    </>
  );
}
```

Q70. Create a useWindowSize Hook.
A:

```javascript
function useWindowSize() {
  const [size, setSize] = useState({
    width: window.innerWidth,
    height: window.innerHeight,
  });

  useEffect(() => {
    const handleResize = () => {
      setSize({
        width: window.innerWidth,
        height: window.innerHeight,
      });
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return size;
}

// Usage
function ResponsiveComponent() {
  const { width } = useWindowSize();
  return width < 768 ? <MobileView /> : <DesktopView />;
}
```

Q71. Create a usePrevious Hook.
A:

```javascript
function usePrevious(value) {
  const ref = useRef();

  useEffect(() => {
    ref.current = value;
  }, [value]);

  return ref.current;
}

// Usage
function Counter() {
  const [count, setCount] = useState(0);
  const prevCount = usePrevious(count);

  return (
    <div>
      <p>
        Current: {count}, Previous: {prevCount}
      </p>
      <button onClick={() => setCount(count + 1)}>Increment</button>
    </div>
  );
}
```

Q72. Create a useInterval Hook.
A:

```javascript
function useInterval(callback, delay) {
  const savedCallback = useRef();

  useEffect(() => {
    savedCallback.current = callback;
  }, [callback]);

  useEffect(() => {
    if (delay !== null) {
      const id = setInterval(() => savedCallback.current(), delay);
      return () => clearInterval(id);
    }
  }, [delay]);
}

// Usage
function Timer() {
  const [count, setCount] = useState(0);
  useInterval(() => {
    setCount(count + 1);
  }, 1000);

  return <div>{count}</div>;
}
```

Q73. Create a useOnClickOutside Hook.
A:

```javascript
function useOnClickOutside(ref, handler) {
  useEffect(() => {
    const listener = (event) => {
      if (!ref.current || ref.current.contains(event.target)) {
        return;
      }
      handler(event);
    };

    document.addEventListener('mousedown', listener);
    return () => document.removeEventListener('mousedown', listener);
  }, [ref, handler]);
}

// Usage
function Dropdown() {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef();

  useOnClickOutside(dropdownRef, () => setIsOpen(false));

  return (
    <div ref={dropdownRef}>
      <button onClick={() => setIsOpen(!isOpen)}>Toggle</button>
      {isOpen && <div>Dropdown content</div>}
    </div>
  );
}
```

Q74. Create a useKeyPress Hook.
A:

```javascript
function useKeyPress(targetKey) {
  const [keyPressed, setKeyPressed] = useState(false);

  useEffect(() => {
    const downHandler = ({ key }) => {
      if (key === targetKey) setKeyPressed(true);
    };
    const upHandler = ({ key }) => {
      if (key === targetKey) setKeyPressed(false);
    };

    window.addEventListener('keydown', downHandler);
    window.addEventListener('keyup', upHandler);

    return () => {
      window.removeEventListener('keydown', downHandler);
      window.removeEventListener('keyup', upHandler);
    };
  }, [targetKey]);

  return keyPressed;
}

// Usage
function Game() {
  const leftPressed = useKeyPress('ArrowLeft');
  const rightPressed = useKeyPress('ArrowRight');

  return (
    <div>
      {leftPressed && <p>Left!</p>}
      {rightPressed && <p>Right!</p>}
    </div>
  );
}
```

Q75. Create a useMediaQuery Hook.
A:

```javascript
function useMediaQuery(query) {
  const [matches, setMatches] = useState(
    () => window.matchMedia(query).matches
  );

  useEffect(() => {
    const mediaQuery = window.matchMedia(query);
    const handler = (e) => setMatches(e.matches);

    mediaQuery.addEventListener('change', handler);
    return () => mediaQuery.removeEventListener('change', handler);
  }, [query]);

  return matches;
}

// Usage
function ResponsiveComponent() {
  const isMobile = useMediaQuery('(max-width: 768px)');

  return <div>{isMobile ? <MobileView /> : <DesktopView />}</div>;
}
```

Q76. What happens when you call setState multiple times?
A: In React 18, multiple setState calls are automatically batched:

```javascript
function Component() {
  const [count, setCount] = useState(0);
  const [flag, setFlag] = useState(false);

  // React 18: Batched (one render)
  function handleClick() {
    setCount((c) => c + 1);
    setFlag((f) => !f);
    // Only re-renders ONCE at the end
  }

  // Even in async code (React 18+)
  async function handleAsync() {
    await fetch('/api');
    setCount((c) => c + 1); // Batched
    setFlag((f) => !f); // Batched
    // Still only one render
  }

  // To force separate renders (rare):
  import { flushSync } from 'react-dom';
  flushSync(() => {
    setCount((c) => c + 1);
  });
  setFlag((f) => !f); // Separate render
}
```

Q77. How do you share state between components?
A: Multiple approaches depending on relationship:

```javascript
// 1. Lift state up to common parent
function Parent() {
  const [count, setCount] = useState(0);
  return (
    <>
      <ChildA count={count} setCount={setCount} />
      <ChildB count={count} />
    </>
  );
}

// 2. Context for deeply nested components
const CountContext = createContext();

function Parent() {
  const [count, setCount] = useState(0);
  return (
    <CountContext.Provider value={{ count, setCount }}>
      <DeepChild />
    </CountContext.Provider>
  );
}

function DeepChild() {
  const { count, setCount } = useContext(CountContext);
}

// 3. Custom Hook for shared logic
function useCounter() {
  const [count, setCount] = useState(0);
  const increment = () => setCount((c) => c + 1);
  return { count, increment };
}

// 4. Redux for global state
// (covered in Redux section)
```

Q78. How does React batching work?
A: React groups multiple state updates into a single re-render:

```javascript
// React 17 and earlier: Only batched in event handlers
function handleClick() {
  setCount((c) => c + 1); // Batched
  setFlag((f) => !f); // Batched
}

setTimeout(() => {
  setCount((c) => c + 1); // NOT batched (separate render)
  setFlag((f) => !f); // NOT batched (separate render)
}, 1000);

// React 18: Automatic batching everywhere
function handleClick() {
  setCount((c) => c + 1); // Batched
  setFlag((f) => !f); // Batched
}

setTimeout(() => {
  setCount((c) => c + 1); // Batched!
  setFlag((f) => !f); // Batched!
}, 1000);

fetch('/api').then(() => {
  setCount((c) => c + 1); // Batched!
  setFlag((f) => !f); // Batched!
});
```

Q79. What are Refs and when to use them?
A: Refs access DOM nodes or persist mutable values without causing re-renders:

```javascript
// DOM access
function TextInput() {
  const inputRef = useRef(null);

  const focusInput = () => {
    inputRef.current.focus();
  };

  return (
    <>
      <input ref={inputRef} />
      <button onClick={focusInput}>Focus</button>
    </>
  );
}

// Storing mutable values (doesn't trigger re-render)
function Timer() {
  const intervalRef = useRef(null);
  const [count, setCount] = useState(0);

  const startTimer = () => {
    intervalRef.current = setInterval(() => {
      setCount((c) => c + 1);
    }, 1000);
  };

  const stopTimer = () => {
    clearInterval(intervalRef.current);
  };

  return (
    <div>
      {count}
      <button onClick={startTimer}>Start</button>
      <button onClick={stopTimer}>Stop</button>
    </div>
  );
}

// Storing previous values
function usePrevious(value) {
  const ref = useRef();
  useEffect(() => {
    ref.current = value;
  });
  return ref.current;
}
```

Q80. Difference between createRef and useRef?
A:

```javascript
// createRef (Class components) - Creates new ref every render
class MyComponent extends React.Component {
  constructor(props) {
    super(props);
    this.myRef = React.createRef(); // Create once in constructor
  }

  componentDidMount() {
    this.myRef.current.focus();
  }

  render() {
    return <input ref={this.myRef} />;
  }
}

// useRef (Functional components) - Persists across renders
function MyComponent() {
  const myRef = useRef(null); // Same ref object across renders

  useEffect(() => {
    myRef.current.focus();
  }, []);

  return <input ref={myRef} />;
}

// Key difference:
function Component() {
  const ref1 = React.createRef(); // NEW ref every render!
  const ref2 = useRef(); // SAME ref every render
}
```

===============================================================================
END OF SECTION 2 (Questions 51-80)
===============================================================================
