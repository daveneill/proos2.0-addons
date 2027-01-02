(()=>{"use strict";function t(t,e,s,i){var a,o=arguments.length,r=o<3?e:null===i?i=Object.getOwnPropertyDescriptor(e,s):i;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)r=Reflect.decorate(t,e,s,i);else for(var n=t.length-1;n>=0;n--)(a=t[n])&&(r=(o<3?a(r):o>3?a(e,s,r):a(e,s))||r);return o>3&&r&&Object.defineProperty(e,s,r),r}var e="M12,2L1,21H23M12,6L19.53,19H4.47M11,10V14H13V10M11,16V18H13V16",s="M8.59,16.58L13.17,12L8.59,7.41L10,6L16,12L10,18L8.59,16.58Z",i="M21 9V7C21 5.35 19.65 4 18 4H14C13.23 4 12.53 4.3 12 4.78C11.47 4.3 10.77 4 10 4H6C4.35 4 3 5.35 3 7V9C1.35 9 0 10.35 0 12V17C0 18.65 1.35 20 3 20V22H5V20H19V22H21V20C22.65 20 24 18.65 24 17V12C24 10.35 22.65 9 21 9M14 6H18C18.55 6 19 6.45 19 7V9.78C18.39 10.33 18 11.12 18 12V14H13V7C13 6.45 13.45 6 14 6M5 7C5 6.45 5.45 6 6 6H10C10.55 6 11 6.45 11 7V14H6V12C6 11.12 5.61 10.33 5 9.78V7M22 17C22 17.55 21.55 18 21 18H3C2.45 18 2 17.55 2 17V12C2 11.45 2.45 11 3 11S4 11.45 4 12V16H20V12C20 11.45 20.45 11 21 11S22 11.45 22 12V17Z";let a=globalThis,o=a.ShadowRoot&&(void 0===a.ShadyCSS||a.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,r=Symbol(),n=new WeakMap;class l{constructor(t,e,s){if(this._$cssResult$=!0,s!==r)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(o&&void 0===t){let s=void 0!==e&&1===e.length;s&&(t=n.get(e)),void 0===t&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&n.set(e,t))}return t}toString(){return this.cssText}}let d=(t,...e)=>new l(1===t.length?t[0]:e.reduce((e,s,i)=>e+(t=>{if(!0===t._$cssResult$)return t.cssText;if("number"==typeof t)return t;throw Error("Value passed to 'css' function must be a 'css' function result: "+t+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(s)+t[i+1],t[0]),t,r),c=o?t=>t:t=>t instanceof CSSStyleSheet?(t=>{let e,s="";for(let e of t.cssRules)s+=e.cssText;return new l("string"==typeof(e=s)?e:e+"",void 0,r)})(t):t,{is:h,defineProperty:p,getOwnPropertyDescriptor:u,getOwnPropertyNames:v,getOwnPropertySymbols:_,getPrototypeOf:m}=Object,g=globalThis,b=g.trustedTypes,f=b?b.emptyScript:"",y=g.reactiveElementPolyfillSupport,w={toAttribute(t,e){switch(e){case Boolean:t=t?f:null;break;case Object:case Array:t=null==t?t:JSON.stringify(t)}return t},fromAttribute(t,e){let s=t;switch(e){case Boolean:s=null!==t;break;case Number:s=null===t?null:Number(t);break;case Object:case Array:try{s=JSON.parse(t)}catch(t){s=null}}return s}},x=(t,e)=>!h(t,e),$={attribute:!0,type:String,converter:w,reflect:!1,useDefault:!1,hasChanged:x};Symbol.metadata??=Symbol("metadata"),g.litPropertyMetadata??=new WeakMap;class k extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=$){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);void 0!==i&&p(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:a}=u(this.prototype,t)??{get(){return this[e]},set(t){this[e]=t}};return{get:i,set(e){let o=i?.call(this);a?.call(this,e),this.requestUpdate(t,o,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??$}static _$Ei(){if(this.hasOwnProperty("elementProperties"))return;let t=m(this);t.finalize(),void 0!==t.l&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty("finalized"))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty("properties")){let t=this.properties;for(let e of[...v(t),..._(t)])this.createProperty(e,t[e])}let t=this[Symbol.metadata];if(null!==t){let e=litPropertyMetadata.get(t);if(void 0!==e)for(let[t,s]of e)this.elementProperties.set(t,s)}for(let[t,e]of(this._$Eh=new Map,this.elementProperties)){let s=this._$Eu(t,e);void 0!==s&&this._$Eh.set(s,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t))for(let s of new Set(t.flat(1/0).reverse()))e.unshift(c(s));else void 0!==t&&e.push(c(t));return e}static _$Eu(t,e){let s=e.attribute;return!1===s?void 0:"string"==typeof s?s:"string"==typeof t?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),void 0!==this.renderRoot&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map;for(let e of this.constructor.elementProperties.keys())this.hasOwnProperty(e)&&(t.set(e,this[e]),delete this[e]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((t,e)=>{if(o)t.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(let s of e){let e=document.createElement("style"),i=a.litNonce;void 0!==i&&e.setAttribute("nonce",i),e.textContent=s.cssText,t.appendChild(e)}})(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(void 0!==i&&!0===s.reflect){let a=(void 0!==s.converter?.toAttribute?s.converter:w).toAttribute(e,s.type);this._$Em=t,null==a?this.removeAttribute(i):this.setAttribute(i,a),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(void 0!==i&&this._$Em!==i){let t=s.getPropertyOptions(i),a="function"==typeof t.converter?{fromAttribute:t.converter}:void 0!==t.converter?.fromAttribute?t.converter:w;this._$Em=i;let o=a.fromAttribute(e,t.type);this[i]=o??this._$Ej?.get(i)??o,this._$Em=null}}requestUpdate(t,e,s,i=!1,a){if(void 0!==t){let o=this.constructor;if(!1===i&&(a=this[t]),!(((s??=o.getPropertyOptions(t)).hasChanged??x)(a,e)||s.useDefault&&s.reflect&&a===this._$Ej?.get(t)&&!this.hasAttribute(o._$Eu(t,s))))return;this.C(t,e,s)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:a},o){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,o??e??this[t]),!0!==a||void 0!==o)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),!0===i&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}let t=this.scheduleUpdate();return null!=t&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[t,e]of this._$Ep)this[t]=e;this._$Ep=void 0}let t=this.constructor.elementProperties;if(t.size>0)for(let[e,s]of t){let{wrapped:t}=s,i=this[e];!0!==t||this._$AL.has(e)||void 0===i||this.C(e,void 0,s,i)}}let t=!1,e=this._$AL;try{(t=this.shouldUpdate(e))?(this.willUpdate(e),this._$EO?.forEach(t=>t.hostUpdate?.()),this.update(e)):this._$EM()}catch(e){throw t=!1,this._$EM(),e}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(t){}firstUpdated(t){}}k.elementStyles=[],k.shadowRootOptions={mode:"open"},k.elementProperties=new Map,k.finalized=new Map,y?.({ReactiveElement:k}),(g.reactiveElementVersions??=[]).push("2.1.2");let S=globalThis,C=t=>t,A=S.trustedTypes,O=A?A.createPolicy("lit-html",{createHTML:t=>t}):void 0,P="$lit$",T=`lit$${Math.random().toFixed(9).slice(2)}$`,R="?"+T,H=`<${R}>`,z=document,E=()=>z.createComment(""),L=t=>null===t||"object"!=typeof t&&"function"!=typeof t,N=Array.isArray,V="[ 	\n\f\r]",I=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,j=/--\x3e/g,D=/>/g,M=RegExp(`>|${V}(?:([^\\s"'>=/]+)(${V}*=${V}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),U=/'/g,W=/"/g,q=/^(?:script|style|textarea|title)$/i,B=(t,...e)=>({_$litType$:1,strings:t,values:e}),F=Symbol.for("lit-noChange"),K=Symbol.for("lit-nothing"),Z=new WeakMap,G=z.createTreeWalker(z,129);function J(t,e){if(!N(t)||!t.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==O?O.createHTML(e):e}class Q{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let a=0,o=0,r=t.length-1,n=this.parts,[l,d]=((t,e)=>{let s=t.length-1,i=[],a,o=2===e?"<svg>":3===e?"<math>":"",r=I;for(let e=0;e<s;e++){let s=t[e],n,l,d=-1,c=0;for(;c<s.length&&(r.lastIndex=c,null!==(l=r.exec(s)));)c=r.lastIndex,r===I?"!--"===l[1]?r=j:void 0!==l[1]?r=D:void 0!==l[2]?(q.test(l[2])&&(a=RegExp("</"+l[2],"g")),r=M):void 0!==l[3]&&(r=M):r===M?">"===l[0]?(r=a??I,d=-1):void 0===l[1]?d=-2:(d=r.lastIndex-l[2].length,n=l[1],r=void 0===l[3]?M:'"'===l[3]?W:U):r===W||r===U?r=M:r===j||r===D?r=I:(r=M,a=void 0);let h=r===M&&t[e+1].startsWith("/>")?" ":"";o+=r===I?s+H:d>=0?(i.push(n),s.slice(0,d)+P+s.slice(d)+T+h):s+T+(-2===d?e:h)}return[J(t,o+(t[s]||"<?>")+(2===e?"</svg>":3===e?"</math>":"")),i]})(t,e);if(this.el=Q.createElement(l,s),G.currentNode=this.el.content,2===e||3===e){let t=this.el.content.firstChild;t.replaceWith(...t.childNodes)}for(;null!==(i=G.nextNode())&&n.length<r;){if(1===i.nodeType){if(i.hasAttributes())for(let t of i.getAttributeNames())if(t.endsWith(P)){let e=d[o++],s=i.getAttribute(t).split(T),r=/([.?@])?(.*)/.exec(e);n.push({type:1,index:a,name:r[2],strings:s,ctor:"."===r[1]?ts:"?"===r[1]?ti:"@"===r[1]?ta:te}),i.removeAttribute(t)}else t.startsWith(T)&&(n.push({type:6,index:a}),i.removeAttribute(t));if(q.test(i.tagName)){let t=i.textContent.split(T),e=t.length-1;if(e>0){i.textContent=A?A.emptyScript:"";for(let s=0;s<e;s++)i.append(t[s],E()),G.nextNode(),n.push({type:2,index:++a});i.append(t[e],E())}}}else if(8===i.nodeType)if(i.data===R)n.push({type:2,index:a});else{let t=-1;for(;-1!==(t=i.data.indexOf(T,t+1));)n.push({type:7,index:a}),t+=T.length-1}a++}}static createElement(t,e){let s=z.createElement("template");return s.innerHTML=t,s}}function Y(t,e,s=t,i){if(e===F)return e;let a=void 0!==i?s._$Co?.[i]:s._$Cl,o=L(e)?void 0:e._$litDirective$;return a?.constructor!==o&&(a?._$AO?.(!1),void 0===o?a=void 0:(a=new o(t))._$AT(t,s,i),void 0!==i?(s._$Co??=[])[i]=a:s._$Cl=a),void 0!==a&&(e=Y(t,a._$AS(t,e.values),a,i)),e}class X{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??z).importNode(e,!0);G.currentNode=i;let a=G.nextNode(),o=0,r=0,n=s[0];for(;void 0!==n;){if(o===n.index){let e;2===n.type?e=new tt(a,a.nextSibling,this,t):1===n.type?e=new n.ctor(a,n.name,n.strings,this,t):6===n.type&&(e=new to(a,this,t)),this._$AV.push(e),n=s[++r]}o!==n?.index&&(a=G.nextNode(),o++)}return G.currentNode=z,i}p(t){let e=0;for(let s of this._$AV)void 0!==s&&(void 0!==s.strings?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}}class tt{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=K,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return void 0!==e&&11===t?.nodeType&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){let s;L(t=Y(this,t,e))?t===K||null==t||""===t?(this._$AH!==K&&this._$AR(),this._$AH=K):t!==this._$AH&&t!==F&&this._(t):void 0!==t._$litType$?this.$(t):void 0!==t.nodeType?this.T(t):N(s=t)||"function"==typeof s?.[Symbol.iterator]?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==K&&L(this._$AH)?this._$AA.nextSibling.data=t:this.T(z.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i="number"==typeof s?this._$AC(t):(void 0===s.el&&(s.el=Q.createElement(J(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let t=new X(i,this),s=t.u(this.options);t.p(e),this.T(s),this._$AH=t}}_$AC(t){let e=Z.get(t.strings);return void 0===e&&Z.set(t.strings,e=new Q(t)),e}k(t){N(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let a of t)i===e.length?e.push(s=new tt(this.O(E()),this.O(E()),this,this.options)):s=e[i],s._$AI(a),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let e=C(t).nextSibling;C(t).remove(),t=e}}setConnected(t){void 0===this._$AM&&(this._$Cv=t,this._$AP?.(t))}}class te{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,a){this.type=1,this._$AH=K,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=a,s.length>2||""!==s[0]||""!==s[1]?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=K}_$AI(t,e=this,s,i){let a=this.strings,o=!1;if(void 0===a)(o=!L(t=Y(this,t,e,0))||t!==this._$AH&&t!==F)&&(this._$AH=t);else{let i,r,n=t;for(t=a[0],i=0;i<a.length-1;i++)(r=Y(this,n[s+i],e,i))===F&&(r=this._$AH[i]),o||=!L(r)||r!==this._$AH[i],r===K?t=K:t!==K&&(t+=(r??"")+a[i+1]),this._$AH[i]=r}o&&!i&&this.j(t)}j(t){t===K?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}}class ts extends te{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===K?void 0:t}}class ti extends te{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==K)}}class ta extends te{constructor(t,e,s,i,a){super(t,e,s,i,a),this.type=5}_$AI(t,e=this){if((t=Y(this,t,e,0)??K)===F)return;let s=this._$AH,i=t===K&&s!==K||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,a=t!==K&&(s===K||i);i&&this.element.removeEventListener(this.name,this,s),a&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}}class to{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){Y(this,t)}}let tr=S.litHtmlPolyfillSupport;tr?.(Q,tt),(S.litHtmlVersions??=[]).push("3.3.3");let tn=globalThis;class tl extends k{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=((t,e,s)=>{let i=s?.renderBefore??e,a=i._$litPart$;if(void 0===a){let t=s?.renderBefore??null;i._$litPart$=a=new tt(e.insertBefore(E(),t),t,void 0,s??{})}return a._$AI(t),a})(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return F}}tl._$litElement$=!0,tl.finalized=!0,tn.litElementHydrateSupport?.({LitElement:tl});let td=tn.litElementPolyfillSupport;td?.({LitElement:tl}),(tn.litElementVersions??=[]).push("4.2.2");let tc=t=>(e,s)=>{void 0!==s?s.addInitializer(()=>{customElements.define(t,e)}):customElements.define(t,e)},th={attribute:!0,type:String,converter:w,reflect:!1,hasChanged:x};function tp(t){return(e,s)=>{let i;return"object"==typeof s?((t=th,e,s)=>{let{kind:i,metadata:a}=s,o=globalThis.litPropertyMetadata.get(a);if(void 0===o&&globalThis.litPropertyMetadata.set(a,o=new Map),"setter"===i&&((t=Object.create(t)).wrapped=!0),o.set(s.name,t),"accessor"===i){let{name:i}=s;return{set(s){let a=e.get.call(this);e.set.call(this,s),this.requestUpdate(i,a,t,!0,s)},init(e){return void 0!==e&&this.C(i,void 0,t,e),e}}}if("setter"===i){let{name:i}=s;return function(s){let a=this[i];e.call(this,s),this.requestUpdate(i,a,t,!0,s)}}throw Error("Unsupported decorator location: "+i)})(t,e,s):(i=e.hasOwnProperty(s),e.constructor.createProperty(s,t),i?Object.getOwnPropertyDescriptor(e,s):void 0)}}function tu(t){return tp({...t,state:!0,attribute:!1})}let tv=(t,e,s)=>(s.configurable=!0,s.enumerable=!0,Reflect.decorate&&"object"!=typeof e&&Object.defineProperty(t,e,s),s);function t_(t,e){return(s,i,a)=>{let o=e=>e.renderRoot?.querySelector(t)??null;if(e){let t,{get:e,set:r}="object"==typeof i?s:a??(t=Symbol(),{get(){return this[t]},set(e){this[t]=e}});return tv(s,i,{get(){let t=e.call(this);return void 0===t&&(null!==(t=o(this))||this.hasUpdated)&&r.call(this,t),t}})}return tv(s,i,{get(){return o(this)}})}}window.__proosKit["components/ha-icon"],window.__proosKit["components/ha-svg-icon"];let tm=window.__proosKit["dialogs/voice-command-dialog/show-ha-voice-command-dialog"],tg=window.__proosKit["panels/config/areas/show-dialog-area-registry-detail"],tb=window.__proosKit["data/area/area_registry"],tf=window.__proosKit["common/areas/areas-floor-hierarchy"],ty=window.__proosKit["panels/config/areas/show-dialog-areas-floors-order"],tw=window.__proosKit["common/config/can_show_page"],tx=window.__proosKit["panels/config/config-sections"];class t$ extends tl{firstUpdated(){this.hass.fetchWithAuth("/api/proos/rooms/photos").then(t=>t.ok?t.json():null).then(t=>{t&&(this._cat={catalog:t.catalog||[],default:"string"==typeof t.default?t.default:""})}).catch(()=>void 0)}_photo(t,e){if(e)return e;if(!this._cat)return null;let s=String(t||"").toLowerCase().replace(/[^a-z0-9 ]+/g," ");for(let t of this._cat.catalog)for(let e of t.keywords||[])if(e&&s.includes(e))return t.url;return this._cat.default||null}_rooms(){let{areas:t,devices:e,entities:s,states:i}=this.hass,a=(0,tf.getAreasOrder)((0,tf.getAreasFloorHierarchy)(Object.values(this.hass.floors||{}),Object.values(t))),o={};for(let e of Object.values(t))o[e.area_id]={id:e.area_id,name:e.name,picture:e.picture,icon:e.icon,devices:0,line:"",lit:0,site:Array.isArray(e.labels)&&e.labels.includes("dashboard_system")};for(let t of Object.values(e))t.area_id&&o[t.area_id]&&!t.disabled_by&&"service"!==t.entry_type&&o[t.area_id].devices++;for(let t of Object.values(s)){if(t.hidden||t.entity_category)continue;let s=t.area_id??(t.device_id?e[t.device_id]?.area_id:void 0),a=s?o[s]:void 0,r=i[t.entity_id];if(!a||!r)continue;let n=t.entity_id.split(".")[0];"light"===n&&"on"===r.state&&a.lit++,"media_player"!==n||["off","unavailable","unknown","standby"].includes(r.state)||a.media&&"playing"!==r.state||(a.media=this.hass.formatEntityState(r))}return Object.values(o).map(t=>({...t,line:t.lit?1===t.lit?"Lights On":`${t.lit} Lights On`:t.media||"Off"})).sort((t,e)=>a.indexOf(t.id)-a.indexOf(e.id))}updated(){document.title="Areas – ProOS"}connectedCallback(){super.connectedCallback(),fetch("/proos_ui/menu.json",{cache:"no-store"}).then(t=>t.ok?t.json():null).then(t=>{let e=[];for(let s of t&&t.sections||[])for(let t of s.subs||[])t&&t.hide&&e.push(...[t.href,...t.match||[]].filter(t=>"string"==typeof t&&t.length>1));this._hidden=e}).catch(()=>void 0)}render(){if(!this.hass)return K;let t=this._rooms(),e=t.find(t=>t.site),s=t.filter(t=>!t.site),a=s.reduce((t,e)=>t+e.devices,0),o=e?e.picture:null;return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>
          ${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}
        </button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Areas</h1>
          <div class="sub">${s.length} rooms · ${a} devices</div>
        </div>
        <button class="add" @click=${this._addRoom}>
          <ha-svg-icon .path=${"M19,13H13V19H11V13H5V11H11V5H13V11H19V13Z"}></ha-svg-icon> Add Room
        </button>
      </div>
      <div class="tabs">
        ${tx.configSections.areas.filter(t=>(0,tw.canShowPage)(this.hass,t)&&!this._hidden.some(e=>t.path===e||t.path.startsWith(e+"/"))).map(t=>B`<a class=${"/config/areas"===t.path?"on":""} href=${t.path}
                >${"/config/areas"===t.path?"Rooms":t.translationKey?this.hass.localize(t.translationKey):t.name}</a
              >`)}
        ${""}
        <a href="#" @click=${this._proOrder}>Floors and Order</a>
      </div>
      ${e?B`<a class="tile hero" href=${`/config/areas/area/${e.id}`}>
            ${o?B`<img class="pic" src=${o} alt="" />`:B`<span class="noimg"><ha-svg-icon .path=${i}></ha-svg-icon></span>`}
            <span class="shade"></span>
            <span class="badge">${e.devices} ${1===e.devices?"device":"devices"}</span>
            <span class="label"
              ><span class="n">${e.name}</span
              ><span class="s">The whole house · ${"Off"===e.line?"Idle":e.line}</span></span
            >
          </a>`:K}
      <div class="head">Rooms</div>
      <div class="grid">
        ${s.map(t=>B`<a class="tile" href=${`/config/areas/area/${t.id}`}>
            ${this._photo(t.name,t.picture)?B`<img class="pic" src=${this._photo(t.name,t.picture)} alt="" />`:B`<span class="noimg"
                  >${t.icon?B`<ha-icon .icon=${t.icon}></ha-icon>`:B`<ha-svg-icon .path=${i}></ha-svg-icon>`}</span
                >`}
            <span class="shade"></span>
            <span class="badge">${t.devices} ${1===t.devices?"device":"devices"}</span>
            <span class="label"><span class="n">${t.name}</span><span class="s">${t.line}</span></span>
          </a>`)}
      </div>
    </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}_addRoom(){(0,tg.showAreaRegistryDetailDialog)(this,{createEntry:async t=>{await (0,tb.createAreaRegistryEntry)(this.hass,t)}})}constructor(...t){super(...t),this.narrow=!1,this._cat=null,this._hidden=[],this._proOrder=t=>{t.preventDefault(),(0,ty.showAreasFloorsOrderDialog)(this,{})}}}t$.styles=d`
    /* register 2074 (measured, C1 phones): no scroll bar takes room from the page */
    :host {
      scrollbar-width: none;
    }
    :host::-webkit-scrollbar {
      display: none;
    }
    :host {
      display: block;
      height: 100%;
      overflow-y: auto;
      background: transparent;
      color: var(--primary-text-color);
    }
    .page {
      padding: 22px 32px 40px;
      box-sizing: border-box;
    }
    a {
      color: inherit;
      text-decoration: none;
    }
    .top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      min-height: 44px;
    }
    /* the back pill and the section tabs, as proos-styles.ts draws them (this page keeps its own stylesheet and had
       neither — seen unstyled on step1m, register 2030) */
    .pill {
      display: inline-flex;
      align-items: center;
      padding: 9px 18px;
      border-radius: 22px;
      background: var(--ha-card-background, #1c1d22);
    backdrop-filter: var(--ha-card-backdrop-filter, none);
      font-weight: 600;
      font-size: 15px;
    }
    .tabs {
      display: flex;
      gap: 6px;
      margin-bottom: 18px;
      border-bottom: 1px solid #23242a;
      overflow-x: auto;
      scrollbar-width: none;
    }
    .tabs a {
      padding: 10px 14px;
      font-size: 15px;
      font-weight: 600;
      color: var(--secondary-text-color);
      border-bottom: 2px solid transparent;
      white-space: nowrap;
    }
    .tabs a.on {
      color: #fff;
      border-bottom-color: #4d63ff;
    }
    .assist {
    /* PROOS PRO 2.0 (register 2064): one Assist bar for every page now (top right, or above the phone's bar) */
    visibility: hidden;
      width: 300px;
      padding: 11px 18px;
      border-radius: 22px;
      border: 0;
      background: var(--ha-card-background, #1c1d22);
    backdrop-filter: var(--ha-card-backdrop-filter, none);
      color: var(--secondary-text-color);
      font: inherit;
      font-size: 15px;
      text-align: start;
      cursor: pointer;
    }
    .titlerow {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      margin-bottom: 22px;
    }
    h1 {
      margin: 6px 0 4px;
      font-size: 34px;
      font-weight: 800;
      letter-spacing: -0.5px;
    }
    .sub {
      color: var(--secondary-text-color);
      font-size: 16px;
    }
    .add {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 10px 16px;
      border-radius: 12px;
      border: 0;
      background: #2139f0;
      color: #fff;
      font: inherit;
      font-size: 15px;
      font-weight: 600;
      cursor: pointer;
    }
    .add ha-svg-icon {
      --mdc-icon-size: 18px;
    }
    .head {
      font-size: 20px;
      font-weight: 700;
      margin: 0 2px 10px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
      gap: 12px;
    }
    /* 2199: 1.0's Home card — full width, taller, apart from the rooms */
    .tile.hero {
      display: block;
      height: 170px;
      margin: 0 0 24px;
    }
    .tile.hero .n {
      font-size: 24px;
    }
    .tile {
      position: relative;
      height: 150px;
      border-radius: 18px;
      overflow: hidden;
      background: var(--ha-card-background, #17181c);
      backdrop-filter: var(--ha-card-backdrop-filter, none);
      border: 1px solid var(--ha-card-border-color, transparent);
      box-sizing: border-box;
    }
    .pic {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
    .noimg {
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(160deg, rgba(255, 255, 255, 0.06), rgba(255, 255, 255, 0.01));
      color: #4a4f63;
    }
    .noimg ha-icon,
    .noimg ha-svg-icon {
      --mdc-icon-size: 56px;
    }
    .shade {
      position: absolute;
      inset: 0;
      background: linear-gradient(180deg, rgba(0, 0, 0, 0.15) 0%, rgba(0, 0, 0, 0.1) 40%, rgba(0, 0, 0, 0.75) 100%);
    }
    .badge {
      position: absolute;
      top: 10px;
      left: 10px;
      padding: 4px 10px;
      border-radius: 10px;
      background: rgba(0, 0, 0, 0.55);
      font-size: 12px;
      font-weight: 600;
    }
    .label {
      position: absolute;
      left: 14px;
      bottom: 12px;
      right: 14px;
    }
    .n {
      display: block;
      font-size: 18px;
      font-weight: 700;
    }
    .s {
      display: block;
      font-size: 13px;
      color: #c9cbd3;
    }
    a.tile:hover .shade {
      background: linear-gradient(180deg, rgba(0, 0, 0, 0.05) 0%, rgba(0, 0, 0, 0.05) 40%, rgba(0, 0, 0, 0.7) 100%);
    }
    /* PROOS PRO 2.0 (register 2064): sheet C1 on a phone — two tiles a row, the round + */
    @media (max-width: 870px) {
      .page {
        padding: 14px 16px 24px;
      }
      .top {
        display: none;
      }
      h1 {
        font-size: 28px;
      }
      /* 2207: the round + is the rulebook's, at phone width only (767 and under, below) — this older 870 rule left
         an iPad held upright (834) with "Add Room" squeezed into a 46-wide button */
      .titlerow {
        align-items: flex-start;
      }
      .grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
      }
      .tile {
        height: 92px;
      }
      .noimg ha-icon,
      .noimg ha-svg-icon {
        --mdc-icon-size: 36px;
      }
      .n {
        font-size: 15px;
      }
    }
  /* ═══ PROOS RULEBOOK (register 2072): the same head as every page, from the mock's own numbers */
  .page {
    padding: 0 var(--pro-gutter, 34px) 40px !important;
  }
  .top {
    position: relative;
    display: block !important;
    /* 2207: ProOS's own pages start at the screen's very top, so the head clears the phone's top edge (safe area)
       itself — on a real iPhone Areas and Assist sat 47 higher than every other page */
    height: calc(var(--pro-title-top, 68px) + var(--safe-area-inset-top, 0px));
    min-height: 0 !important;
  }
  .top .pill {
    position: absolute;
    top: calc(var(--pro-assist-top, 25px) + 1px + var(--safe-area-inset-top, 0px));
    left: 0;
    height: 33px;
    box-sizing: border-box;
    padding: 0 16px !important;
    font-size: 14px !important;
    font-weight: 600;
    border-radius: 20px !important;
    background: rgba(255, 255, 255, 0.08) !important;
  }
  @media (max-width: 767px), (max-height: 500px) {
    .top {
      display: block !important;
      height: calc(var(--pro-title-top, 26px) + var(--safe-area-inset-top, 0px));
    }
    .top:has(.pill) {
      height: calc(53px + var(--safe-area-inset-top, 0px));
    }
    .top .pill {
      top: calc(14px + var(--safe-area-inset-top, 0px));
    }
  }
  .titlerow {
    align-items: flex-start !important;
    margin: 0 0 18px !important;
  }
  h1 {
    margin: 0 !important;
    font-size: var(--pro-title-fs, 34px) !important;
    line-height: var(--pro-title-lh, 41px) !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px !important;
  }
  .sub {
    margin-top: 2px;
    font-size: var(--pro-sub-fs, 15px) !important;
    line-height: var(--pro-sub-lh, 19px);
  }
  .titlerow > button,
  .titlerow > .btn,
  .titlerow > .add {
    margin-top: calc(var(--pro-btn-top, 93px) - var(--pro-title-top, 68px));
    height: var(--pro-btn-h, 37px);
    padding: 0 18px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 700;
  }
  .head {
    font-size: 17px !important;
    font-weight: 700 !important;
    margin: 0 2px 9px !important;
  }

  /* register 2073 — sheet C1/C2 measured: tabs 14 under the line under the name (14/600, 9×13), 16 to the first
     heading; tiles 112 high, corners 16; a phone's page button is the round + (42) */
  .titlerow {
    margin-bottom: calc(var(--pro-tabs-gap, 14px)) !important;
  }
  .tabs {
    gap: 4px !important;
    margin: 0 0 16px !important;
  }
  .tabs a {
    padding: 9px 13px !important;
    font-size: 14px !important;
    line-height: 17px;
    font-weight: 600 !important;
  }
  /* 2212 (Dave 29 Dec 17:31, 1.0 pictures): 1.0's tile size — the Home tile and every room tile the same height
     (150 on an iPad or Mac, read from the rulebook file); a phone keeps the rulebook's phone tile */
  .tile {
    height: var(--r-room-tile-h, 112px) !important;
    border-radius: 16px !important;
  }
  /* 2212b (Dave 17:51 "I said the home area tile not all of them"): only the Home tile takes 1.0's height */
  .tile.hero {
    height: var(--r-home-tile-h, 150px) !important;
  }
  @media (max-width: 767px), (max-height: 500px) {
    .tile.hero {
      height: var(--r-ph-home-tile-h, 112px) !important;
    }
  }
  /* register 2074 (measured, C1): 4 across on a Mac and an iPad held sideways, 2 on anything narrower */
  .grid {
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 12px !important;
  }
  @media (min-width: 1024px) and (min-height: 501px) {
    .grid {
      grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
    }
  }
  @media (max-width: 767px), (max-height: 500px) {
    .grid {
      grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    }
  }
  .list {
    border-radius: 16px !important;
  }
  @media (max-width: 767px), (max-height: 500px) {
    .titlerow > .add,
    .titlerow > .btn:not(.quiet) {
      width: var(--pro-btn-h, 42px) !important;
      height: var(--pro-btn-h, 42px) !important;
      padding: 0 !important;
      border-radius: 21px !important;
      margin-top: calc(var(--pro-btn-top, 29px) - var(--pro-title-top, 26px)) !important;
      justify-content: center;
      /* register 2085: the round + carries no words (read on the box: "Add Room" wrapped inside the circle) */
      font-size: 0 !important;
      gap: 0 !important;
    }
  }

  `,t([tp({attribute:!1})],t$.prototype,"hass",void 0),t([tp({type:Boolean})],t$.prototype,"narrow",void 0),t([tu()],t$.prototype,"_cat",void 0),t([tu()],t$.prototype,"_hidden",void 0),t$=t([tc("proos-areas")],t$);let tk=window.__proosKit["common/navigate"],tS=window.__proosKit["data/repairs"],tC=window.__proosKit["data/update"],tA=d`
  :host {
    display: block;
    height: 100%;
    overflow-y: auto;
    overflow-x: hidden;
    background: transparent;
    color: var(--primary-text-color);
  }
  /* No width cap: the page fills the space beside the menu. (A 1180px cap left ~130pt empty on the right of a 12.9"
     iPad with the menu slid back — Dave, 19 Dec 15:35, register 2028.) */
  .page {
    padding: 22px 32px 40px;
    box-sizing: border-box;
    /* 2219 (Dave 29 Dec 22:26, Home on his closed Duo: "the entire screen moves up and down including the side menu"):
       a page shorter than the screen gave the phone nothing of its own to scroll, so a swipe dragged the whole app,
       menu and all. One pixel more than the page's own height keeps every swipe in the page. */
    min-height: calc(100% + 1px);
  }
  a {
    color: inherit;
    text-decoration: none;
  }
  .top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    min-height: 44px;
  }
  .pill {
    display: inline-flex;
    align-items: center;
    padding: 9px 18px;
    border-radius: 22px;
    background: var(--ha-card-background, #1c1d22);
    backdrop-filter: var(--ha-card-backdrop-filter, none);
    font-weight: 600;
    font-size: 15px;
  }
  .assist {
    /* PROOS PRO 2.0 (register 2064): one Assist bar for every page now (top right, or above the phone's bar) */
    visibility: hidden;
    margin-inline-start: auto;
    width: 300px;
    padding: 11px 18px;
    border-radius: 22px;
    border: 0;
    background: var(--ha-card-background, #1c1d22);
    backdrop-filter: var(--ha-card-backdrop-filter, none);
    color: var(--secondary-text-color);
    font: inherit;
    font-size: 15px;
    text-align: start;
    cursor: pointer;
  }
  .titlerow {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 12px;
    margin-bottom: 18px;
  }
  h1 {
    margin: 6px 0 4px;
    font-size: 34px;
    font-weight: 800;
    letter-spacing: -0.5px;
  }
  .sub {
    color: var(--secondary-text-color);
    font-size: 16px;
  }
  .btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 10px 16px;
    border-radius: 12px;
    border: 0;
    background: #2139f0;
    color: #fff;
    font: inherit;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    white-space: nowrap;
  }
  .btn.quiet {
    background: #23252c;
  }
  .btn.small {
    padding: 7px 12px;
    font-size: 13px;
    border-radius: 10px;
  }
  .tabs {
    display: flex;
    gap: 6px;
    margin-bottom: 18px;
    border-bottom: 1px solid #23242a;
  }
  .tabs a {
    padding: 10px 14px;
    font-size: 15px;
    font-weight: 600;
    color: var(--secondary-text-color);
    border-bottom: 2px solid transparent;
  }
  .tabs.scroll {
    overflow-x: auto;
    scrollbar-width: none;
  }
  .tabs a {
    white-space: nowrap;
  }
  .tabs a.on {
    color: #fff;
    border-bottom-color: #4d63ff;
  }
  .tiles {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 12px;
    margin-bottom: 24px;
  }
  .tile {
    background: var(--card-background-color);
    border-radius: 18px;
    padding: 18px;
  }
  .v {
    font-size: 32px;
    font-weight: 700;
  }
  .v.good {
    color: #5fd48e;
  }
  .v.warn {
    color: #f5b14c;
  }
  .v.bad {
    color: #ff6b6b;
  }
  .l {
    color: var(--secondary-text-color);
    font-size: 15px;
  }
  .head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-size: 20px;
    font-weight: 700;
    margin: 0 2px 10px;
  }
  .head a {
    font-size: 14px;
    font-weight: 600;
    color: #8b97ff;
  }
  .list {
    background: var(--card-background-color);
    border-radius: 18px;
    overflow: hidden;
    margin-bottom: 22px;
  }
  .row {
    display: flex;
    align-items: center;
    /* register 2077: the rulebook row — 62 high, 10/14, 12 gap (was 14/16 padding, 66–68 high) */
    gap: var(--pro-row-gap, 12px);
    min-height: var(--pro-row-h, 62px);
    box-sizing: border-box;
    padding: var(--pro-row-pad, 10px) var(--pro-row-pad-x, 14px);
    border-bottom: 1px solid #23242a;
  }
  .row:last-child {
    border-bottom: 0;
  }
  a.row:hover {
    background: var(--ha-card-background, #1c1d22);
    backdrop-filter: var(--ha-card-backdrop-filter, none);
  }
  .ricon {
    width: var(--pro-row-tile, 34px);
    height: var(--pro-row-tile, 34px);
    border-radius: 10px;
    flex: none;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #23252c;
    color: #c9cbd3;
  }
  .ricon ha-svg-icon {
    --mdc-icon-size: 20px;
  }
  .ricon.blue {
    background: #232845;
    color: #8b97ff;
  }
  .ricon.amber {
    background: #3a3222;
    color: #f5b14c;
  }
  .ricon.red {
    background: #3a221e;
    color: #ff7a66;
  }
  .ricon.green {
    background: #16301f;
    color: #6fe3a0;
  }
  .rtext {
    flex: 1;
    min-width: 0;
  }
  .rname {
    display: block;
    font-weight: 600;
    font-size: var(--pro-row-title-fs, 16px);
    line-height: var(--pro-row-title-lh, 20px);
  }
  .rline {
    display: block;
    color: var(--secondary-text-color);
    font-size: var(--pro-row-sub-fs, 13px);
    line-height: var(--pro-row-sub-lh, 16px);
    margin-top: 3px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .rline.wrap {
    white-space: normal;
    line-height: 1.35;
  }
  .chip {
    padding: 3px 9px;
    border-radius: 8px;
    background: #26272d;
    color: #c9cbd3;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    white-space: nowrap;
  }
  .chip.green {
    background: #16301f;
    color: #6fe3a0;
  }
  .chip.amber {
    background: #3a3222;
    color: #f5b14c;
  }
  .chip.red {
    background: #3a1c1f;
    color: #ff8a8a;
  }
  .chev {
    color: var(--secondary-text-color);
    flex: none;
  }
  .empty {
    padding: 18px 16px;
    color: var(--secondary-text-color);
  }
  /* register 2069: nothing on these pages scrolls sideways on a phone */
  .cols > * {
    min-width: 0;
  }
  .cols {
    display: grid;
    grid-template-columns: 1.2fr 1fr;
    gap: 18px;
    align-items: start;
  }
  @media (max-width: 870px) {
    .assist {
      display: none;
    }
    h1 {
      font-size: 28px;
    }
  }
  @media (max-width: 900px) {
    .cols {
      grid-template-columns: 1fr;
    }
    .page {
      padding: 16px;
    }
  }
  /* ═══ PROOS RULEBOOK (register 2072): the same head as every page, from the mock's own numbers */
  .page {
    padding: 0 var(--pro-gutter, 34px) 40px !important;
  }
  .top {
    position: relative;
    display: block !important;
    /* 2207: ProOS's own pages start at the screen's very top, so the head clears the phone's top edge (safe area)
       itself — on a real iPhone Areas and Assist sat 47 higher than every other page */
    height: calc(var(--pro-title-top, 68px) + var(--safe-area-inset-top, 0px));
    min-height: 0 !important;
  }
  .top .pill {
    position: absolute;
    top: calc(var(--pro-assist-top, 25px) + 1px + var(--safe-area-inset-top, 0px));
    left: 0;
    height: 33px;
    box-sizing: border-box;
    padding: 0 16px !important;
    font-size: 14px !important;
    font-weight: 600;
    border-radius: 20px !important;
    background: rgba(255, 255, 255, 0.08) !important;
  }
  @media (max-width: 767px), (max-height: 500px) {
    .top {
      display: block !important;
      height: calc(var(--pro-title-top, 26px) + var(--safe-area-inset-top, 0px));
    }
    .top:has(.pill) {
      height: calc(53px + var(--safe-area-inset-top, 0px));
    }
    .top .pill {
      top: calc(14px + var(--safe-area-inset-top, 0px));
    }
  }
  .titlerow {
    align-items: flex-start !important;
    margin: 0 0 18px !important;
  }
  h1 {
    margin: 0 !important;
    font-size: var(--pro-title-fs, 34px) !important;
    line-height: var(--pro-title-lh, 41px) !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px !important;
  }
  .sub {
    margin-top: 2px;
    font-size: var(--pro-sub-fs, 15px) !important;
    line-height: var(--pro-sub-lh, 19px);
  }
  .titlerow > button,
  .titlerow > .btn,
  .titlerow > .add {
    margin-top: calc(var(--pro-btn-top, 93px) - var(--pro-title-top, 68px));
    height: var(--pro-btn-h, 37px);
    padding: 0 18px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 700;
  }
  .head {
    font-size: 17px !important;
    font-weight: 700 !important;
    margin: 0 2px 9px !important;
  }

  /* register 2073 — sheet C1/C2 measured: tabs 14 under the line under the name (14/600, 9×13), 16 to the first
     heading; tiles 112 high, corners 16; a phone's page button is the round + (42) */
  .titlerow {
    margin-bottom: calc(var(--pro-tabs-gap, 14px)) !important;
  }
  /* register 2074 — measured against C1/C2: a heading sits 4 below its gap (the sheets' .head margin), so tabs keep
     12 under them; no scroll bar takes room from the page */
  :host {
    scrollbar-width: none;
  }
  :host::-webkit-scrollbar {
    display: none;
  }
  .head {
    margin-top: 4px !important;
  }
  .tabs {
    gap: 4px !important;
    margin: 0 0 12px !important;
  }
  .tabs a {
    padding: 9px 13px !important;
    font-size: 14px !important;
    line-height: 17px;
    font-weight: 600 !important;
  }
  .tile {
    height: 112px !important;
    border-radius: 16px !important;
  }
  .list {
    border-radius: 16px !important;
  }
  @media (max-width: 767px), (max-height: 500px) {
    .titlerow > .add,
    .titlerow > .btn:not(.quiet) {
      width: var(--pro-btn-h, 42px) !important;
      height: var(--pro-btn-h, 42px) !important;
      padding: 0 !important;
      border-radius: 21px !important;
      margin-top: calc(var(--pro-btn-top, 29px) - var(--pro-title-top, 26px)) !important;
      justify-content: center;
      /* register 2085: the round button carries no words, only its sign */
      font-size: 0 !important;
      gap: 0 !important;
    }
  }


  /* register 2074: a phone or closed Duo held sideways shows two columns, as the sheets */
  @media (max-height: 500px) and (min-width: 560px) {
    .cols {
      grid-template-columns: 1fr 1fr !important;
    }
  }

  /* register 2074 (measured, C2): columns 1.25 : 1 as every sheet */
  .cols {
    grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr);
  }
  @media (max-width: 900px) {
    .cols {
      grid-template-columns: minmax(0, 1fr);
    }
  }
  @media (max-height: 500px) and (min-width: 560px) {
    .cols {
      grid-template-columns: 1fr 1fr !important;
    }
  }

  /* register 2075: buttons, pills, chips and tiles press in when tapped (the sheets' motion) */
  button,
  .btn,
  .pill,
  .pk,
  .add,
  .tile,
  .rc {
    transition:
      transform 0.18s ease,
      filter 0.25s,
      box-shadow 0.3s;
  }
  button:active,
  .btn:active,
  .pill:active,
  .pk:active,
  .add:active {
    transform: scale(0.95);
  }
  .tile:active,
  .rc:active {
    transform: scale(0.97);
  }
  .row,
  .pro-row {
    transition: background 0.25s;
  }

  /* register 2075: a live chip's dot pulses; a chip needing attention glows (the sheets' motion) */
  .chip.green {
    position: relative;
    padding-left: 20px !important;
  }
  .chip.green::before {
    content: "";
    position: absolute;
    left: 8px;
    top: 50%;
    width: 7px;
    height: 7px;
    margin-top: -3.5px;
    border-radius: 50%;
    background: #5fd08a;
    animation: pro-live 2.2s infinite;
  }
  @keyframes pro-live {
    0% {
      box-shadow: 0 0 0 0 rgba(95, 208, 138, 0.6);
    }
    70% {
      box-shadow: 0 0 0 8px rgba(95, 208, 138, 0);
    }
    100% {
      box-shadow: 0 0 0 0 rgba(95, 208, 138, 0);
    }
  }
  .chip.amber,
  .chip.warn {
    animation: pro-warn 2.6s ease-in-out infinite;
  }
  @keyframes pro-warn {
    50% {
      box-shadow: 0 0 16px rgba(240, 178, 77, 0.45);
    }
  }
`;class tO extends tl{connectedCallback(){super.connectedCallback(),this._subscribe()}willUpdate(){this._subscribe()}_subscribe(){this.hass&&!this._unsub&&(this.hass.fetchWithAuth("/api/proos/whoami").then(t=>t.ok?t.json():null).then(t=>{this._proDev=!!t&&"developer"===t.tier,this._issues=this._proAll.filter(t=>!t.ignored&&(this._proDev||"proos"===t.domain))}).catch(()=>void 0),this._unsub=Promise.resolve((0,tS.subscribeRepairsIssueRegistry)(this.hass.connection,t=>{this._proAll=t.issues,this._issues=t.issues.filter(t=>!t.ignored&&(this._proDev||"proos"===t.domain)),this.hass.loadBackendTranslation("issues",[...new Set(this._issues.map(t=>t.domain))])})))}disconnectedCallback(){super.disconnectedCallback(),this._unsub?.then(t=>t()),this._unsub=void 0}_isSite(t){let e=this.hass.areas[t];return!!e&&Array.isArray(e.labels)&&e.labels.includes("dashboard_system")}_rooms(){let{areas:t,entities:e,devices:s,states:i}=this.hass,a={};for(let e of Object.values(t))this._isSite(e.area_id)||(a[e.area_id]={id:e.area_id,name:e.name,lit:0,playing:!1,line:""});let o={};for(let t of Object.values(e)){if(t.hidden||t.entity_category)continue;let e=t.area_id??(t.device_id?s[t.device_id]?.area_id:void 0),r=e?a[e]:void 0,n=i[t.entity_id];if(!r||!n)continue;let l=t.entity_id.split(".")[0];if("light"===l&&"on"===n.state&&r.lit++,"media_player"===l&&"playing"===n.state){r.playing=!0;let t=n.attributes.media_title;o[r.id]=t?`Playing \xb7 ${t}`:"Playing"}}for(let t of Object.values(a)){let e=[];o[t.id]&&e.push(o[t.id]),t.lit&&e.push(1===t.lit?"Lights On":`${t.lit} Lights On`),t.line=e.join(" · ")}return Object.values(a)}_sitePicture(){let t=Object.values(this.hass.areas).find(t=>this._isSite(t.area_id));return t?.picture||null}_core(){let t=Object.keys(this.hass.states).find(t=>t.startsWith("update.proos_core"));return t?this.hass.states[t]:void 0}_issueTitle(t){return this.hass.localize(`component.${t.issue_domain||t.domain}.issues.${t.translation_key}.title`,t.translation_placeholders||void 0)||t.issue_id}updated(){document.title="Home – ProOS"}render(){if(!this.hass)return K;let t=this._rooms(),i=t.filter(t=>t.line).sort((t,e)=>t.name.localeCompare(e.name)),a=i.length,o=i.filter(t=>!t.playing).length,r=this._core(),n=r?.attributes.installed_version,l=[...r&&(0,tC.updateCanInstall)(r)?[{title:"ProOS Core update available",text:`${r.attributes.installed_version??""} → ${r.attributes.latest_version??""}`,action:"Update",go:"/config/updates"}]:[],...this._issues.map(t=>({title:this._issueTitle(t),text:"critical"===t.severity?"Critical":"error"===t.severity?"Error":"Warning",action:t.is_fixable?"Fix":"Open",go:"/config/repairs"}))],d=this._sitePicture(),c=[`${t.length} ${1===t.length?"room":"rooms"}`,n?`ProOS Core ${n}`:""].filter(Boolean).join(" · "),h=this._issues.length;return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>
          ${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}
        </button>
      </div>
      <div class="hero">
        ${d?B`<img src=${d} alt="" />`:B`<div class="nopic"></div>`}
        <div class="shade"></div>
        <div class="herotext">
          <div class="name">${this.hass.config.location_name}</div>
          <div class="hs">${c}</div>
        </div>
      </div>
      <a class="status ${h?"warn":"ok"}" href="/config/repairs">
        <span class="ricon ${h?"amber":"green"}"
          ><ha-svg-icon .path=${h?e:"M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z"}></ha-svg-icon
        ></span>
        <span class="rtext">
          ${h?B`<span class="rname">${1===h?"1 repair needs attention":`${h} repairs need attention`}</span>
                <span class="rline wrap">${this._issues.slice(0,3).map(t=>this._issueTitle(t)).join(" · ")}</span>`:B`<span class="rname">System<span class="sep"></span><span class="val">Normal</span></span>`}
        </span>
      </a>
      <div class="stats">
        <a class="tile" href="/config/areas/dashboard"><div class="v">${t.length}</div><div class="l">Rooms</div></a>
        <div class="tile"><div class="v">${a}</div><div class="l">Rooms Active</div></div>
        <div class="tile"><div class="v">${o}</div><div class="l">Rooms Lit</div></div>
      </div>
      ${i.length||l.length?B`<div class=${i.length&&l.length?"cols":"one"}>
            ${i.length?B`<div>
                  <div class="head"><span>On Now</span><a href="/config/areas/dashboard">All Rooms</a></div>
                  <div class="list">
                    ${i.map(t=>B`<a class="row" href=${`/config/areas/area/${t.id}`}>
                        <span class="ricon ${t.playing?"blue":"lit"}"
                          ><ha-svg-icon .path=${t.playing?"M8,5.14V19.14L19,12.14L8,5.14Z":"M12,2A7,7 0 0,1 19,9C19,11.38 17.81,13.47 16,14.74V17A1,1 0 0,1 15,18H9A1,1 0 0,1 8,17V14.74C6.19,13.47 5,11.38 5,9A7,7 0 0,1 12,2M9,21V20H15V21A1,1 0 0,1 14,22H10A1,1 0 0,1 9,21M12,4A5,5 0 0,0 7,9C7,11.05 8.23,12.81 10,13.58V16H14V13.58C15.77,12.81 17,11.05 17,9A5,5 0 0,0 12,4Z"}></ha-svg-icon
                        ></span>
                        <span class="rtext"><span class="rname">${t.name}</span><span class="rline">${t.line}</span></span>
                        <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
                      </a>`)}
                  </div>
                </div>`:K}
            ${l.length?B`<div>
                  <div class="head"><span>Needs Attention</span><a href="/config/repairs">Open Repairs</a></div>
                  <div class="list">
                    ${l.map(t=>B`<a class="row" href=${t.go}>
                        <span class="ricon amber"><ha-svg-icon .path=${e}></ha-svg-icon></span>
                        <span class="rtext"><span class="rname">${t.title}</span><span class="rline">${t.text}</span></span>
                        <button class="btn small" @click=${e=>this._go(e,t.go)}>${t.action}</button>
                      </a>`)}
                  </div>
                </div>`:K}
          </div>`:K}
    </div>`}_go(t,e){t.preventDefault(),t.stopPropagation(),(0,tk.navigate)(e)}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._issues=[],this._proDev=!1,this._proAll=[]}}tO.styles=[tA,d`
      /* 1.0's Home hero: the Home area's picture at 1.0's height (the room page's rulebook height) */
      .hero {
        position: relative;
        height: var(--r-room-hero-h, 230px);
        border-radius: 22px;
        overflow: hidden;
        margin: 16px 0 16px;
        background: #17181c;
      }
      .hero img {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
      .nopic {
        position: absolute;
        inset: 0;
        background: linear-gradient(160deg, #262b45, #131419 70%);
      }
      .shade {
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg, rgba(0, 0, 0, 0.05), rgba(0, 0, 0, 0.7));
      }
      .herotext {
        position: absolute;
        left: 22px;
        right: 22px;
        bottom: 18px;
      }
      .name {
        font-size: 36px;
        font-weight: 700;
        line-height: 1.1;
      }
      .hs {
        margin-top: 6px;
        font-size: 15px;
        color: #d6d8de;
      }
      .status {
        display: flex;
        align-items: center;
        gap: var(--pro-row-gap, 12px);
        min-height: var(--pro-row-h, 62px);
        box-sizing: border-box;
        padding: var(--pro-row-pad, 10px) var(--pro-row-pad-x, 14px);
        border-radius: 18px;
        background: var(--card-background-color);
      }
      .status.warn {
        background: #2a2118;
      }
      .sep {
        display: inline-block;
        width: 1px;
        height: 14px;
        margin: 0 10px;
        vertical-align: -2px;
        background: rgba(255, 255, 255, 0.25);
      }
      .val {
        color: #6fe3a0;
      }
      .stats {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 12px;
        margin: 14px 0 24px;
      }
      .ricon.lit {
        background: #3a3222;
        color: #f5c46a;
      }
      .chev {
        color: var(--secondary-text-color);
        flex: none;
      }
      /* one part alone runs the page's full width; two sit side by side as every page's columns (the shared rule) */
      .one {
        display: block;
      }
      /* 2218 (Dave 29 Dec 22:17, 1.0's room page on his closed Duo): on a phone the picture is 1.0's phone height
         (pro.html @media max-width 700: .px-hero 200), from the rulebook file */
      @media (max-width: 700px) {
        .hero {
          height: var(--r-ph-room-hero-h, 200px);
        }
      }
      @media (max-width: 600px) {
        .name {
          font-size: 30px;
        }
        .tile {
          padding: 14px;
        }
        .v {
          font-size: 26px;
        }
        .l {
          font-size: 13px;
        }
      }
    `],t([tp({attribute:!1})],tO.prototype,"hass",void 0),t([tp({type:Boolean})],tO.prototype,"narrow",void 0),t([tu()],tO.prototype,"_issues",void 0),t([tu()],tO.prototype,"_proDev",void 0),tO=t([tc("proos-home")],tO);let tP=window.__proosKit["resources/proos/proos-menu-rules"],tT=[["light","Light"],["curtain","Curtain"],["music","Music"],["ac","AC"],["red","Red"],["green","Green"],["blue","Blue"],["yellow","Yellow"]],tR={light:["Lights Page","All Lights On / Off"],curtain:["Shades Page","Open / Close All"],music:["Music Player","Play / Pause"],ac:["Climate Page","Climate On / Off"],red:["The Source’s Own Red","Nothing"],green:["The Source’s Own Green","Nothing"],blue:["The Source’s Own Blue","Nothing"],yellow:["The Source’s Own Yellow","Nothing"]},tH=[["lights","Lights","Every light in the room"],["media","Music","The room's speaker"],["covers","Shades","Every shade in the room"],["climate","Climate","The room's thermostat"],["activities","Activities","Watch, listen — the room's activities"]],tz=[["scene","Scenes"],["weather","Weather"],["security","Security"],["people","People"],["sun","Sun"],["irrigation","Irrigation"],["assist","Ask ProOS"]],tE={red:"#e5484d",green:"#30a46c",blue:"#3e63dd",yellow:"#f5d90a"},tL=t=>t?t.open?"open:"+t.open:t.do?"do:"+t.do:t.scene?"scene:"+t.scene:t.script?"script:"+t.script:t.activity?"activity:"+t.activity:"none":"none",tN=["home","lights","climate","access","security","irrigation","cameras","media","music","scenes"],tV=[[null,"Panel's Own"],[30,"30 Sec"],[60,"1 Min"],[120,"2 Min"],[300,"5 Min"],[0,"Never"]];class tI extends tl{connectedCallback(){super.connectedCallback(),this._timer=window.setInterval(()=>this._refresh(),5e3)}disconnectedCallback(){super.disconnectedCallback(),this._timer&&window.clearInterval(this._timer)}willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load(!0))}updated(){document.title="Screens – ProOS"}async _core(t,e){let s=await this.hass.fetchWithAuth(`/api/proos/${t}`,{method:void 0===e?"GET":"POST",headers:{"Content-Type":"application/json"},body:void 0===e?void 0:JSON.stringify(e)}),i=await s.json().catch(()=>({}));if(!s.ok||i&&i.error)throw Error(i&&i.error||`ProOS Core answered ${s.status}`);return i}async _load(t){await Promise.all([this._loadPanels(t),this._loadRemotes(),this._refresh()]),this._read=!0}async _loadPanels(t){try{let e=await this._core("layouts?summary=1"),s={};Object.entries(e&&e.screens||{}).forEach(([t,e])=>{"wall"===e.kind&&(s[t]=e)}),this._panels=s,t&&Object.keys(s).forEach(t=>s[t].shot&&this._shot(t))}catch(t){}}async _shot(t){let e;try{let s=await this.hass.fetchWithAuth(`/api/proos/panels/shot?screen=${encodeURIComponent(t)}`),i=s.headers.get("content-type")||"";if(s.ok&&i.startsWith("image/"))e={url:URL.createObjectURL(await s.blob()),at:new Date};else{let t=await s.json().catch(()=>({}));e={why:t.why||t.error||"No picture came back"}}}catch(t){e={why:"ProOS Core did not answer"}}let s=this._shots[t];s?.url&&URL.revokeObjectURL(s.url),this._shots={...this._shots,[t]:e}}async _loadRemotes(){try{let t=await this._core("remotes");this._remotes=t.remotes||[],this._waiting=t.waiting||[]}catch(t){}}async _refresh(){if(this.hass){try{let t=await this._core("dashboard/clients");this._clients=(t.clients||[]).filter(t=>"box-kiosk"!==t.device),this._ver=t.version||0,this._seenEver=t.seen_ever||0}catch(t){}this._waiting.length&&this._loadRemotes()}}_area(t){return t&&this.hass.areas[t]?.name||""}_online(t){return null!=t.seen_ago&&t.seen_ago<150}_seen(t){if(this._online(t))return"Online";if(null==t.seen_ago)return"Not seen since ProOS Core started";let e=Math.round(t.seen_ago/60);return`Last seen ${e<60?`${e} min`:`${Math.round(e/60)} h`} ago`}_time(t){try{return t?t.toLocaleTimeString([],{hour:"numeric",minute:"2-digit"}):""}catch(t){return""}}_pic(t,e=!1){let s=this._shots[t],i=this._panels[t];return B`<div class="pic ${e?"big":""}">
      ${s?.url?B`<img src=${s.url} alt="" /><span class="at">${this._time(s.at)}</span>`:B`<span class="nopic">${i?.shot?s?.why?s.why:"Taking a picture…":"No picture from this panel"}</span>`}
    </div>`}_say(t){this._note=t,window.setTimeout(()=>{this._note===t&&(this._note="")},4e3)}async _post(t){try{return await this._core("layouts",t)}catch(t){return this._say(t.message||"Could not save"),null}}async _micToRoom(t,e){if(t&&e)try{let s=await this.hass.callWS({type:"config/entity_registry/get",entity_id:t});s?.device_id&&await this.hass.callWS({type:"config/device_registry/update",device_id:s.device_id,area_id:e})}catch(t){}}async _set(t,e){let s=this._sel,i=this._panels[s]?.settings||{};await this._post({screen:s,settings:{[t]:e}})&&("home_room"===t&&e&&i.mic&&await this._micToRoom(i.mic,e),"mic"===t&&e&&i.home_room&&await this._micToRoom(e,i.home_room),await this._loadPanels(!1),this._say("rooms"===t||"rest"===t?"Saved — the panel picks it up within a minute":"Saved"))}async _rename(){let t=this.shadowRoot?.getElementById("wp-name")?.value.trim();t&&this._sel&&await this._post({rename:!0,screen:this._sel,name:t})&&(await this._loadPanels(!1),this._say("Renamed"))}async _forget(){if(!this._forgetArm){this._forgetArm=!0;return}await this._post({forget:!0,screen:this._sel})&&(this._forgetArm=!1,this._sel=null,await this._loadPanels(!1),this._say("Panel forgotten"))}async _accept(t){try{await this._core("remotes",{accept:t}),this._say("Accepted — the remote signs in within a few seconds"),this._loadRemotes()}catch(t){this._say(t.message||"Could not accept")}}async _cmd(t,e=""){try{await this.hass.callService("input_text","set_value",{value:`${t}|${e}|${Date.now()}`},{entity_id:"input_text.proos_dashboard_cmd"}),this._say("Sent to the dashboards")}catch(t){this._say("Could not send")}}async _publish(){let t=0;try{t=(await this._core("dashboard/publish",{})).version||0}catch(t){this._say(`Dashboards not updated — ${t.message}`);return}try{await this.hass.callService("input_text","set_value",{value:`dashupdate|${t}|${Date.now()}`},{entity_id:"input_text.proos_dashboard_cmd"})}catch(t){}this._say(`Updating dashboards to v${t}`),this._refresh()}render(){return this.hass?this._wpe?this._renderWpe():this._rsel?this._renderRemote(this._rsel):this._sel?this._renderPanel(this._sel):this._renderList():K}_tabs(){let t=(0,tP.proSectionTabs)(window.location.pathname);return t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}_renderList(){let t=Object.keys(this._panels).sort((t,e)=>!!this._online(this._panels[e])-!!this._online(this._panels[t])),e=this._clients.filter(t=>t.online).length,i={};return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Screens</h1>
          <div class="sub">
            ${t.length} ${1===t.length?"wall panel":"wall panels"} · ${this._remotes.length}
            ${1===this._remotes.length?"remote":"remotes"} · ${this._clients.length}
            ${1===this._clients.length?"app dashboard":"app dashboards"}
          </div>
        </div>
      </div>
      ${this._tabs()} ${this._note?B`<div class="note">${this._note}</div>`:K}

      <div class="head">Wall Panels</div>
      <div class="list">
        ${t.length?B`<a class="row allwp" href="#" @click=${t=>this._wpeOpen(t,"")}>
              <span class="rtext"><span class="rname">All Wall Panels</span><span class="rline">The layout every panel uses, room by room</span></span>
              <span class="btn quiet small">Edit Layout</span>
            </a>`:K}
        ${!this._read?B`<div class="empty">Looking for wall panels…</div>`:t.length?t.map(t=>{let e=this._panels[t],i=e.settings||{},a=this._area(i.home_room);return B`<a class="row tall" href="#" @click=${e=>this._open(e,t)}>
                  ${this._pic(t)}
                  <span class="rtext"
                    ><span class="rname">${e.name||"Wall Panel"}</span
                    ><span class="rline ${this._online(e)?"ok":""}">${this._seen(e)}</span
                    ><span class="chips"
                      >${a?B`<span class="chip">${a}</span>`:B`<span class="chip amber">No Home Room</span>`}
                      ${i.mic?B`<span class="chip green">Mic: ${this.hass.states[i.mic]?.attributes.friendly_name||i.mic}</span>`:B`<span class="chip">No Mic</span>`}
                      <span class="chip"
                        >${e.pages&&e.pages.length?`Own layout for ${e.pages.length} ${1===e.pages.length?"page":"pages"}`:"Shared layout"}</span
                      ></span
                    ></span
                  >
                  <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
                </a>`}):B`<div class="empty">No wall panels yet</div>`}
      </div>

      <div class="head">Remotes<span class="hint">ProOS Remote on the Astrion HA100</span></div>
      <div class="list">
        ${this._waiting.map(t=>B`<div class="row waiting">
            <span class="code">${t.code}</span>
            <span class="rtext"
              ><span class="rname">New Remote Waiting</span
              ><span class="rline">${t.model||"HA100"} · ${t.serial} — accept it only if the remote in your hand shows this code</span></span
            >
            <button class="btn small blue" @click=${()=>this._accept(t.serial)}>Accept</button>
          </div>`)}
        ${this._remotes.map(t=>{let e=this._area(t.home_room);return B`<a class="row" href="#" @click=${e=>this._openRemote(e,t.serial)}>
            <span class="ricon blue"><ha-svg-icon .path=${"M9,2C7.89,2 7,2.89 7,4V20C7,21.11 7.89,22 9,22H15C16.11,22 17,21.11 17,20V4C17,2.89 16.11,2 15,2H13V4H11V2H9M11,6H13V8H15V10H13V12H11V10H9V8H11V6M9,14H11V16H9V14M13,14H15V16H13V14M9,18H11V20H9V18M13,18H15V20H13V18Z"}></ha-svg-icon></span>
            <span class="rtext"
              ><span class="rname">${t.name||"Remote"}</span
              ><span class="rline ${t.online?"ok":""}">${t.online?"Online":t.last_seen?"Not online":"Not seen yet"}</span
              ><span class="chips"
                >${e?B`<span class="chip">${e}</span>`:B`<span class="chip amber">No Home Room</span>`}
                <span class="chip">${"all"===t.rooms?"All Rooms":"Only This Room"}</span>
                ${null!=t.battery?B`<span class="chip ${t.battery<20?"red":""}">${t.battery}%${t.docked?" · On the Dock":""}</span>`:K}
              </span></span
            >
            <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
          </a>`})}
        ${!this._waiting.length&&!this._remotes.length?B`<div class="empty">No remote yet</div>`:K}
      </div>

      <div class="head">App Dashboards<span class="hint">${this._clients.length?`${e} connected`:""}</span></div>
      <div class="list">
        ${this._clients.length?this._clients.map(t=>{let e=t.name||"Dashboard";i[e]=(i[e]||0)+1;let s=e+(i[e]>1?` (${i[e]})`:""),a=t.online?t.version===this._ver?"Up to date":"Updating…":"Asleep · updates on wake";return B`<div class="row">
                <span class="ricon"><ha-svg-icon .path=${"M19,18H5V6H19M21,4H3C1.89,4 1,4.89 1,6V18A2,2 0 0,0 3,20H21A2,2 0 0,0 23,18V6C23,4.89 22.1,4 21,4M7,8H13V13H7V8M14,8H17V10H14V8M17,11V16H14V11H17M7,14H13V16H7V14Z"}></ha-svg-icon></span>
                <span class="rtext"><span class="rname">${s}</span></span>
                <span class="chip ${!t.online?"":t.version===this._ver?"green":"amber"}">${a}</span>
              </div>`}):B`<div class="empty">
              ${this._seenEver?"Screens have connected before but none are linked right now — they re-link within a few seconds of a dashboard being opened or woken.":"No screen has linked to this ProOS Core yet. A dashboard links itself when it opens."}
            </div>`}
        <div class="row actions"><button class="btn blue" @click=${this._publish}>Update All Dashboards</button></div>
      </div>

      <div class="head">Control a Screen</div>
      <div class="list form">
        <div class="frow">
          <select id="cs-page">
            ${tN.map(t=>B`<option value=${t}>Go to ${t.charAt(0).toUpperCase()+t.slice(1)}</option>`)}
          </select>
          <button class="btn" @click=${()=>this._cmd("goto",(this.shadowRoot?.getElementById("cs-page")).value)}>Send</button>
        </div>
        <div class="frow">
          <input id="cs-room" type="text" placeholder="…or a room name" @keydown=${this._roomKey} />
        </div>
        <div class="frow">
          <input id="cs-msg" type="text" placeholder="Show a message — e.g. Commissioning complete" />
          <button class="btn" @click=${this._message}>Send</button>
        </div>
        <div class="frow"><button class="btn" @click=${()=>this._cmd("reload")}>Reload the dashboard app</button></div>
      </div>

      <div class="head">Re-discover Devices</div>
      <div class="list form"><div class="frow"><button class="btn" @click=${()=>this._cmd("rediscover")}>Send</button></div></div>
    </div>`}_open(t,e){t.preventDefault(),this._sel=e,this._forgetArm=!1,this._panels[e]?.shot&&this._shot(e),this.scrollTop=0}_renderPanel(t){let e=this._panels[t];if(!e)return B`<div class="page">
        <div class="top"><a class="pill" href="#" @click=${this._back}>‹ Screens</a></div>
        <div class="list"><div class="empty">This panel is no longer listed.</div></div>
      </div>`;let s=e.settings||{},i=this._area(s.home_room),a=this._shots[t],o=Object.values(this.hass.areas).filter(t=>!(t.labels||[]).includes("dashboard_system")),r=Object.keys(this.hass.states).filter(t=>t.startsWith("assist_satellite."));return B`<div class="page">
      <div class="top"><a class="pill" href="#" @click=${this._back}>‹ Screens</a></div>
      <div class="titlerow"><div><h1>${e.name||"Wall Panel"}</h1><div class="sub">${this._seen(e)}</div></div></div>
      ${this._note?B`<div class="note">${this._note}</div>`:K}

      <div class="head">Actual Screen</div>
      <div class="list form">
        <div class="shotrow">
          ${this._pic(t,!0)}
          <div class="rtext">
            <span class="rline wrap"
              >${a?.url?`Taken ${this._time(a.at)}, when you opened this page. A new one is taken each time you come back.`:e.shot?"Taking a picture of the screen…":"This panel cannot send a picture of itself."}</span
            >
            ${e.shot?B`<button class="btn small" @click=${()=>this._shot(t)}>Take Another</button>`:K}
          </div>
        </div>
      </div>

      <div class="head">Name</div>
      <div class="list form">
        <div class="hint2">What it is called in Pro and in Health.</div>
        <div class="frow">
          <input id="wp-name" type="text" .value=${e.name||"Wall Panel"} @keydown=${t=>"Enter"===t.key&&this._rename()} />
          <button class="btn" @click=${this._rename}>Save</button>
        </div>
      </div>

      <div class="head">Home Room</div>
      <div class="list form">
        <div class="hint2">Where the panel is. It wakes on this room, and "turn on the lights" said to its microphone means this room.</div>
        <div class="frow">
          <select @change=${t=>this._set("home_room",t.target.value||null)}>
            <option value="">Not set</option>
            ${o.map(t=>B`<option value=${t.area_id} ?selected=${t.area_id===s.home_room}>${t.name}</option>`)}
          </select>
        </div>
        <div class="hint2">${this._micLine(s)}</div>
      </div>

      <div class="head">Microphone</div>
      <div class="list form">
        <div class="frow">
          <select @change=${t=>this._set("mic",t.target.value||null)}>
            <option value="">No microphone — touch only</option>
            ${r.map(t=>B`<option value=${t} ?selected=${t===s.mic}>
                ${this.hass.states[t].attributes.friendly_name||t} · ${this.hass.states[t].state}
              </option>`)}
          </select>
        </div>
        <div class="hint2">Replies are spoken through the speaker in ${i||"the panel's room"}.</div>
      </div>

      <div class="head">Screen</div>
      <div class="list form">
        <div class="setrow">
          <div class="rtext"><span class="rname">Rooms It Can Show</span><span class="rline">${"home"===s.rooms&&i?`${i} only`:`Every room${i?`, waking on ${i}`:""}`}</span></div>
          <div class="seg">
            ${[["all","Every Room"],["home",`${i||"Home Room"} Only`]].map(([t,e])=>B`<button class=${(s.rooms||"all")===t?"on":""} @click=${()=>this._set("rooms",t)}>${e}</button>`)}
          </div>
        </div>
        <div class="setrow">
          <div class="rtext"><span class="rname">Resting Screen</span><span class="rline">The photo and clock, after the panel is left untouched</span></div>
          <div class="seg">
            ${tV.map(([t,e])=>{let i="number"==typeof s.rest?s.rest:null;return B`<button class=${i===t?"on":""} @click=${()=>this._set("rest",t)}>${e}</button>`})}
          </div>
        </div>
        <div class="setrow">
          <div class="rtext"><span class="rname">Locked</span><span class="rline">The homeowner uses it but can't change it — everything is set here</span></div>
          <span class="chip green">Always</span>
        </div>
      </div>

      <div class="head">Layout</div>
      <div class="list form">
        <div class="setrow">
          <div class="rtext">
            <span class="rline"
              >${e.pages&&e.pages.length?`This panel has its own layout for ${e.pages.length} ${1===e.pages.length?"page":"pages"}; every other page uses the layout for All Wall Panels.`:"Uses the layout for All Wall Panels."}</span
            >
          </div>
          <button class="btn small" @click=${e=>this._wpeOpen(e,t)}>Edit Layout</button>
        </div>
      </div>

      <div class="head">Forget This Panel</div>
      <div class="list form">
        <div class="frow"><button class="btn ${this._forgetArm?"red":""}" @click=${this._forget}>${this._forgetArm?"Tap Again to Forget":"Forget"}</button></div>
      </div>
    </div>`}_openRemote(t,e){t.preventDefault(),this._rsel=e,this._sel=null,this._forgetArm=!1,this._rmMapRoom=null,this.scrollTop=0}async _rmRoomActs(t){if(!t||this._rmActs[t])return;let e=[];try{e=((await this._core(`rooms/${encodeURIComponent(t)}/activities`)).activities||[]).filter(t=>"tv_off"!==t.key&&"display_on"!==t.kind)}catch(t){e=[]}this._rmActs={...this._rmActs,[t]:e}}async _rmSet(t){try{await this._core("remotes",{...t,serial:this._rsel}),await this._loadRemotes(),this._say("Saved — the remote picks it up within a few seconds")}catch(t){this._say(t.message||"Could not save")}}_rmSetKey(t,e,s,i){let a=null;if("default"===i)a="default";else if("none"!==i){let e=i.indexOf(":"),s=i.slice(0,e),o=i.slice(e+1),r={[s]:o};("scene"===s||"script"===s)&&(r.label=this.hass.states[o]?.attributes.friendly_name||o),"activity"===s&&(r.label=(this._rmActs[t]||[]).find(t=>t.key===o)?.label||o),a=r}this._rmSet({map:{area:t,key:e,which:s,action:a}})}async _rmForget(){if(!this._forgetArm){this._forgetArm=!0;return}try{await this._core("remotes",{forget:this._rsel}),this._say("Remote forgotten"),this._rsel=null,this._loadRemotes()}catch(t){this._say(t.message||"Could not forget")}}_rmOptions(t,e,s,i){let a=tR[t][+("press"!==e)],o=Object.keys(this.hass.states),r=o.filter(t=>t.startsWith("scene.")),n=o.filter(t=>t.startsWith("script.")&&!t.startsWith("script.proos_")),l=t=>this.hass.states[t].attributes.friendly_name||t,d=(t,e)=>B`<option value=${t} ?selected=${s===t}>${e}</option>`;return B`${d("default","Default · "+a)}${d("none","Nothing")}
      <optgroup label="Open a Page">
        ${[["lights","Lights"],["shades","Shades"],["music","Music"],["climate","Climate"],["activities","Activities"],["rooms","Rooms"]].map(([t,e])=>d("open:"+t,e+" Page"))}
      </optgroup>
      <optgroup label="Whole Room">
        ${[["lights_toggle","All Lights On / Off"],["covers_toggle","Open / Close All Shades"],["music_play_pause","Music Play / Pause"],["climate_toggle","Climate On / Off"]].map(([t,e])=>d("do:"+t,e))}
      </optgroup>
      ${i.length?B`<optgroup label="Activities">${i.map(t=>d("activity:"+t.key,t.label))}</optgroup>`:K}
      ${r.length?B`<optgroup label="Scenes">${r.map(t=>d("scene:"+t,l(t)))}</optgroup>`:K}
      ${n.length?B`<optgroup label="Scripts">${n.map(t=>d("script:"+t,l(t)))}</optgroup>`:K}`}_renderRemote(t){let e,s=this._remotes.find(e=>e.serial===t),i=B`<div class="top"><a class="pill" href="#" @click=${this._backRemote}>‹ Screens</a></div>`;if(!s)return B`<div class="page">${i}<div class="list"><div class="empty">This remote is no longer listed.</div></div></div>`;let a=Object.values(this.hass.areas).filter(t=>!(t.labels||[]).includes("dashboard_system")),o=this._area(s.home_room),r=this._rmMapRoom||s.home_room||"";r&&!this._rmActs[r]&&this._rmRoomActs(r);let n=this._rmActs[r]||[],l=(s.maps||{})[r]||{},d=s.online?"Online":s.last_seen?"Last seen "+((e=Math.round((Date.now()/1e3-s.last_seen)/60))<60?e+" min":Math.round(e/60)+" h")+" ago":"Not seen yet";return B`<div class="page">
      ${i}
      <div class="titlerow"><div><h1>${s.name||"Remote"}</h1><div class="sub">${d}</div></div></div>
      ${this._note?B`<div class="note">${this._note}</div>`:K}
      <div class="head">Actual Screen</div>
      <div class="list form">
        <div class="frow rmshot">
          <div class="rmpic">
            ${s.shot?B`<img src=${s.shot} alt="" />${s.shot_at?B`<span class="at">${this._time(new Date(1e3*s.shot_at))}</span>`:K}`:B`<span>${s.online?"Picture coming…":"No picture yet"}</span>`}
          </div>
          <div class="chips">
            <span class="chip">${s.model||"HA100"}</span>
            ${null!=s.battery?B`<span class="chip">Battery ${s.battery}%${s.docked?" · On the Dock":""}</span>`:K}
            ${s.app?B`<span class="chip">App ${s.app}</span>`:K}<span class="chip">${s.serial}</span>
          </div>
        </div>
      </div>
      <div class="head">Name</div>
      <div class="list form">
        <div class="frow">
          <input id="rm-name" .value=${s.name||""} @keydown=${t=>"Enter"===t.key&&this._rmRename()} />
          <button class="btn" @click=${this._rmRename}>Save</button>
        </div>
      </div>
      <div class="head">Home Room<span class="hint">The room it opens on, and the room “turn on the lights” means when you speak into it</span></div>
      <div class="list form">
        <div class="frow">
          <select @change=${t=>this._rmSet({home_room:t.target.value||null})}>
            <option value="">Not set</option>
            ${a.map(t=>B`<option value=${t.area_id} ?selected=${t.area_id===s.home_room}>${t.name}</option>`)}
          </select>
        </div>
      </div>
      <div class="head">Rooms It Controls</div>
      <div class="list">
        <div class="setrow">
          <div class="rtext">
            <span class="rline"
              >${"all"===s.rooms?`Every room — Channel steps through them when nothing is playing, Home goes back to ${o||"its home room"}`:`${o||"Its home room"} only`}</span
            >
          </div>
          <div class="seg">
            ${[["home",`${o||"Home Room"} Only`],["all","All Rooms"]].map(([t,e])=>B`<button class=${(s.rooms||"home")===t?"on":""} @click=${()=>this._rmSet({rooms:t})}>${e}</button>`)}
          </div>
        </div>
      </div>
      <div class="head">
        Button Map
        <select class="hsel" @change=${t=>{this._rmMapRoom=t.target.value}}>
          ${a.map(t=>B`<option value=${t.area_id} ?selected=${t.area_id===r}>${t.name}</option>`)}
        </select>
      </div>
      <div class="list form">
        ${r?B`<div class="rmgrid rmhead"><span>Key</span><span>Press</span><span>Hold</span></div>
              ${tT.map(([t,e])=>{let s=l[t]||{},i="press"in s?tL(s.press):"default",a="long"in s?tL(s.long):"default";return B`<div class="rmgrid">
                  <span class="rmkey"
                    >${tE[t]?B`<i style="background:${tE[t]}"></i>`:B`<b>${e.toUpperCase()}</b>`}${e}</span
                  >
                  <select @change=${e=>this._rmSetKey(r,t,"press",e.target.value)}>
                    ${this._rmOptions(t,"press",i,n)}
                  </select>
                  <select @change=${e=>this._rmSetKey(r,t,"long",e.target.value)}>
                    ${this._rmOptions(t,"long",a,n)}
                  </select>
                </div>`})}
              <div class="frow"><button class="btn quiet" @click=${()=>this._rmSet({reset_map:r})}>Reset to Defaults</button></div>`:B`<div class="empty">Set a Home Room first.</div>`}
      </div>
      <div class="head">Forget This Remote<span class="hint">Signs the remote out</span></div>
      <div class="list form">
        <div class="frow"><button class="btn ${this._forgetArm?"red":""}" @click=${this._rmForget}>${this._forgetArm?"Tap Again to Forget":"Forget"}</button></div>
      </div>
    </div>`}_wpeAreas(){return Object.values(this.hass.areas).filter(t=>!(t.labels||[]).includes("dashboard_system"))}_wpeEntArea(t){let e=this.hass.entities[t];return e?e.area_id?e.area_id:e.device_id&&this.hass.devices[e.device_id]?.area_id||null:null}_wpeName(t){return this.hass.states[t]?.attributes.friendly_name||t}_wpeKindOf(t){let e=t.split(".")[0];if("light"===e){let e=this.hass.states[t];if(!e)return"Light";let s=e.attributes.supported_color_modes||[];return s.some(t=>/^(hs|xy|rgb|rgbw|rgbww)$/.test(t))?"Colour":s.includes("color_temp")?"White Tones":s.some(t=>"onoff"!==t)?"Dimmer":"Switch"}return({media_player:"Music",cover:"Shade",climate:"Climate",camera:"Camera",lock:"Lock",scene:"Scene",script:"Activity",fan:"Fan",switch:"Switch"})[e]||e}_wpeRoomDefault(t){let e=this.hass.states["sensor.proos_activity_"+t],s=e?.attributes.devices||{};return e&&!["unknown","unavailable"].includes(e.state)&&!e.attributes.provisional&&Object.values(s).some(t=>t&&"display"===t.role)?[{id:"activities"}]:[]}_wpeLabel(t,e){let s=this._area(e)||"";switch(t.id){case"lights":{let t=Object.keys(this.hass.entities).filter(t=>t.startsWith("light.")&&!this.hass.entities[t].hidden&&this._wpeEntArea(t)===e).length;return["Lights",`${t} in ${s} — each with its own card`]}case"media":return["Music","The speaker in "+s];case"covers":return["Shades","Every shade in "+s];case"climate":return["Climate","The thermostat in "+s];case"activities":return["Activities","The room's activities"];case"device":{let s=this._wpeEntArea(t.entity||"");return[this._wpeName(t.entity||""),this._wpeKindOf(t.entity||"")+(s&&s!==e?" · from "+(this._area(s)||"another room"):"")]}case"camera":return[t.entity?this._wpeName(t.entity):"Camera","Camera"];default:{let e=tz.find(e=>e[0]===t.id);return[e?e[1]:t.id,"Whole house"]}}}_wpeOpen(t,e){t.preventDefault(),t.stopPropagation();let s=e&&this._panels[e]?.settings?.home_room||this._wpeAreas()[0]?.area_id||"";this._wpe={screen:e,page:"",res:null,list:[],dirty:!1,adding:null},this._wpeLoad(s),this.scrollTop=0}async _wpeLoad(t){if(!this._wpe)return;let e=null;try{e=await this._core(`layouts?kind=wall&screen=${encodeURIComponent(this._wpe.screen||"")}`)}catch(t){e=null}let s={...this._wpe,page:t?"room_"+t:"",res:e,adding:null,dirty:!1,list:[]};s.list=this._wpeCurrent(s).map(t=>({...t})),this._wpe=s}_wpeSource(t){let e=t.res||{},s=t.page;if(!t.screen)return Array.isArray((e.default||{})[s])?["own","Set for All Wall Panels"]:["room","Nothing set yet — every panel starts empty (a room with a display shows its Activities)"];let i=(e.scopes||{})[s];return"screen"===i?["own","This panel's own layout"]:"default"===i?["all","From All Wall Panels"]:"fallback"===i?["ipad","From the iPad layout (no wall layout set for this room yet)"]:["room","Nothing set yet — the panel starts empty (a room with a display shows its Activities)"]}_wpeCurrent(t){let e=t.res||{},s=t.page;if(t.screen){let t=(e.pages||{})[s];if(Array.isArray(t))return t}else{let t=(e.default||{})[s];if(Array.isArray(t))return t}return this._wpeRoomDefault(s.replace(/^room_/,""))}_wpeEdit(t){if(!this._wpe)return;let e=this._wpe.list.slice();t(e),this._wpe={...this._wpe,list:e,dirty:!0}}_wpePick(t){if(this._wpe?.dirty){this._say("Not saved — save, or pick the room again to leave it"),this._wpe={...this._wpe,dirty:!1};return}this._wpeLoad(t)}async _wpeSave(t){let e=this._wpe;e&&("screen"!==t||e.screen)&&await this._post({kind:"wall",screen:e.screen||"",page:e.page,widgets:e.list,scope:t})&&(this._say("default"===t?"Saved for All Wall Panels":"Saved to this panel"),await this._loadPanels(!1),this._wpeLoad(e.page.replace(/^room_/,"")))}async _wpeClear(){let t=this._wpe;!t||await this._post({clear:!0,screen:t.screen,page:t.page})&&(this._say("This room now follows All Wall Panels"),await this._loadPanels(!1),this._wpeLoad(t.page.replace(/^room_/,"")))}_wpeAddList(t,e){let s=(t,e,s,i)=>B`<button class="wopt" @click=${()=>this._wpeEdit(e=>e.push({...t,uid:"w"+Date.now().toString(36)+Math.random().toString(36).slice(2,6)}))}>
        <span class="rtext"><span class="rname">${e}</span><span class="rline">${s}</span></span>${i?B`<span class="chip ${"Colour"===i?"blue":""}">${i}</span>`:K}
      </button>`;if("room"===t.adding)return tH.map(([t,i,a])=>s({id:t},i,a+" — "+(this._area(e)||"this room"),""));if("house"===t.adding)return tz.map(([t,e])=>s({id:t},e,"Whole house",""));let i={light:["light"],device:["switch","fan","lock","scene","script","media_player","cover","climate"],camera:["camera"]}[t.adding||""]||[],a=Object.keys(this.hass.entities).filter(t=>!this.hass.entities[t].hidden&&i.includes(t.split(".")[0])).sort((t,s)=>(this._wpeEntArea(t)!==e)-(this._wpeEntArea(s)!==e)||this._wpeName(t).localeCompare(this._wpeName(s))).slice(0,60);return a.length?a.map(e=>s("camera"===t.adding?{id:"camera",entity:e}:{id:"device",entity:e},this._wpeName(e),this._area(this._wpeEntArea(e)||"")||"Not in a room",this._wpeKindOf(e))):B`<div class="empty">None on the box.</div>`}_renderWpe(){let t=this._wpe,e=t.page.replace(/^room_/,""),s=this._wpeSource(t),i=t.res||{},a=t.screen?`${this._panels[t.screen]?.name||"Wall Panel"} — Layout`:"All Wall Panels — Layout",o=!!t.screen&&"own"===s[0],r=t.screen?this._shots[t.screen]:void 0;return B`<div class="page">
      <div class="top"><a class="pill" href="#" @click=${this._wpeBack}>‹ ${t.screen?this._panels[t.screen]?.name||"Wall Panel":"Screens"}</a></div>
      <div class="titlerow"><div><h1>${a}</h1><div class="sub">Room by room. The panel's Home page is its own and is not edited here.</div></div></div>
      ${this._note?B`<div class="note">${this._note}</div>`:K}
      <div class="wpegrid">
        <div class="list">
          <div class="lhead">Rooms</div>
          ${this._wpeAreas().map(s=>{let a="room_"+s.area_id,o=t.screen?({screen:"This Panel",default:"All Panels",fallback:"iPad"})[(i.scopes||{})[a]]||"Room":Array.isArray((i.default||{})[a])?"Set":"—";return B`<button class="wroom ${s.area_id===e?"on":""}" @click=${()=>this._wpePick(s.area_id)}>
              <span>${s.name}</span><span class="rline">${o}</span>
            </button>`})}
        </div>
        <div>
          <div class="list form">
            <div class="lhead">
              ${this._area(e)||"Choose a room"}
              <button class="btn quiet small push" @click=${()=>{this._wpe={...t,adding:t.adding?null:"room"}}}>+ Add Widget</button>
            </div>
            <div class="rline pad">${s[1]}${t.dirty?B` · <b class="amber">not saved</b>`:K}</div>
            ${o?B`<div class="frow"><button class="btn quiet" @click=${this._wpeClear}>Use All Panels Layout</button></div>`:K}
            ${t.adding?B`<div class="wadd">
                  <div class="seg">
                    ${[["room","This Room"],["light","A Light"],["device","A Device"],["camera","A Camera"],["house","Whole House"]].map(([e,s])=>B`<button class=${t.adding===e?"on":""} @click=${()=>{this._wpe={...t,adding:e}}}>${s}</button>`)}
                  </div>
                  <div class="wopts">${this._wpeAddList(t,e)}</div>
                  <div class="rline">Any room's devices can go on any page. A colour lamp gets the colour wheel on the panel; a switch gets a plain button.</div>
                </div>`:K}
            <div class="wlist">
              ${t.list.length?t.list.map((s,i)=>{let a=this._wpeLabel(s,e),o="device"===s.id&&"Colour"===this._wpeKindOf(s.entity||"");return B`<div class="wrow">
                      <span class="rtext"><span class="rname">${a[0]}${o?B` <span class="chip blue">Colour</span>`:K}</span><span class="rline">${a[1]}</span></span>
                      <button class="btn quiet small" ?disabled=${0===i} @click=${()=>this._wpeEdit(t=>{[t[i-1],t[i]]=[t[i],t[i-1]]})}>↑</button>
                      <button class="btn quiet small" ?disabled=${i===t.list.length-1} @click=${()=>this._wpeEdit(t=>{[t[i+1],t[i]]=[t[i],t[i+1]]})}>↓</button>
                      <button class="btn quiet small" @click=${()=>this._wpeEdit(t=>{t.splice(i,1)})}>✕</button>
                    </div>`}):B`<div class="empty">No widgets — the room page will be empty.</div>`}
            </div>
            <div class="frow end">
              ${t.screen?B`<button class="btn quiet" @click=${()=>this._wpeSave("default")}>Save for All Panels</button>
                    <button class="btn" @click=${()=>this._wpeSave("screen")}>Save to This Panel</button>`:B`<button class="btn" @click=${()=>this._wpeSave("default")}>Save for All Panels</button>`}
            </div>
            <div class="rline pad">Saving updates the panel within a minute.</div>
          </div>
          ${t.screen&&this._panels[t.screen]?.shot?B`<div class="list form">
                <div class="lhead">On the Panel<button class="btn quiet small push" @click=${()=>this._shot(t.screen)}>Take a Picture</button></div>
                <div class="frow">${r&&r.url?this._pic(t.screen,!0):B`<span class="rline">See what the panel shows right now.</span>`}</div>
              </div>`:K}
        </div>
      </div>
    </div>`}_rmRename(){let t=(this.renderRoot.querySelector("#rm-name")?.value||"").trim();t&&this._rmSet({name:t})}_micLine(t){if(!t.mic)return"No microphone chosen for this panel yet.";let e=this.hass.entities[t.mic],s=e?.device_id?this.hass.devices[e.device_id]?.area_id:void 0;if(!s)return"The microphone is not in a room yet.";let i=s===t.home_room;return`The microphone hears for ${this._area(s)||s}${i?" ✓":t.home_room?" — not the home room; choose the room again to move it":""}.`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._panels={},this._shots={},this._remotes=[],this._waiting=[],this._clients=[],this._ver=0,this._seenEver=0,this._read=!1,this._sel=null,this._forgetArm=!1,this._rsel=null,this._wpe=null,this._rmMapRoom=null,this._rmActs={},this._note="",this._first=!1,this._roomKey=t=>{if("Enter"!==t.key)return;let e=t.target;this._cmd("goto",e.value),e.value=""},this._message=()=>{let t=this.shadowRoot?.getElementById("cs-msg");this._cmd("message",t.value),t.value=""},this._back=t=>{t.preventDefault(),this._sel=null},this._backRemote=t=>{t.preventDefault(),this._rsel=null},this._wpeBack=t=>{t.preventDefault();let e=this._wpe?.screen||"";this._wpe=null,this._sel=e||null}}}tI.styles=[tA,d`
      .head {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
      }
      .hint {
        font-size: 13px;
        font-weight: 400;
        color: var(--secondary-text-color);
      }
      .hint2 {
        font-size: 13px;
        color: var(--secondary-text-color);
        padding: 12px 14px 0;
      }
      .note {
        margin: 0 0 12px;
        padding: 10px 14px;
        border-radius: 12px;
        background: rgba(77, 99, 255, 0.14);
        font-size: 14px;
      }
      .row.tall {
        align-items: center;
      }
      .chips {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-top: 8px;
      }
      .rline.ok {
        color: #3ec77e;
      }
      .chev {
        color: var(--secondary-text-color);
        flex: none;
      }
      .pic {
        width: 150px;
        height: 84px;
        border-radius: 10px;
        overflow: hidden;
        flex: none;
        background: #0b0b0d;
        box-shadow:
          0 0 0 3px #0b0b0d,
          0 0 0 4px rgba(255, 255, 255, 0.14);
        display: grid;
        place-items: center;
        position: relative;
      }
      .pic.big {
        width: min(400px, 100%);
        height: auto;
        aspect-ratio: 16 / 9;
      }
      .pic img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
      }
      .pic .at {
        position: absolute;
        right: 6px;
        bottom: 5px;
        font-size: 10px;
        background: rgba(0, 0, 0, 0.6);
        border-radius: 6px;
        padding: 1px 5px;
      }
      .nopic {
        font-size: 11px;
        color: var(--secondary-text-color);
        padding: 6px;
        text-align: center;
      }
      .waiting {
        background: linear-gradient(90deg, rgba(91, 108, 255, 0.18), rgba(91, 108, 255, 0.04));
      }
      .code {
        font-size: 30px;
        font-weight: 300;
        letter-spacing: 6px;
        font-variant-numeric: tabular-nums;
        flex: none;
      }
      .row.actions {
        justify-content: flex-start;
      }
      .form {
        padding-bottom: 12px;
      }
      .frow {
        display: flex;
        gap: 8px;
        padding: 12px 14px 0;
      }
      .frow input,
      .frow select {
        flex: 1;
        min-width: 0;
        box-sizing: border-box;
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 14px;
      }
      .wpegrid {
        display: grid;
        grid-template-columns: minmax(180px, 240px) 1fr;
        gap: 14px;
        align-items: start;
      }
      @media (max-width: 700px) {
        .wpegrid {
          grid-template-columns: 1fr;
        }
      }
      .lhead {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 12px 14px 4px;
        font-size: 15px;
        font-weight: 600;
      }
      .push {
        margin-left: auto;
      }
      .pad {
        display: block;
        padding: 4px 14px 0;
      }
      .wroom {
        display: flex;
        width: 100%;
        align-items: center;
        gap: 10px;
        padding: 10px 14px;
        border: 0;
        background: transparent;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 15px;
        text-align: left;
        cursor: pointer;
      }
      .wroom span:first-child {
        flex: 1;
      }
      .wroom.on {
        background: rgba(255, 255, 255, 0.11);
      }
      .wlist {
        margin: 10px 14px 0;
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        overflow: hidden;
      }
      .wrow {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 10px 12px;
        border-top: 0.5px solid rgba(255, 255, 255, 0.08);
      }
      .wrow:first-child {
        border-top: 0;
      }
      .wrow .rtext {
        flex: 1;
        min-width: 0;
      }
      .wadd {
        margin: 12px 14px 0;
        padding: 12px;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.04);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .wopts {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
        gap: 8px;
        max-height: 300px;
        overflow: auto;
      }
      .wopt {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 10px 12px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.05);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        color: var(--primary-text-color);
        font: inherit;
        text-align: left;
        cursor: pointer;
      }
      .wopt .rtext {
        flex: 1;
        min-width: 0;
      }
      .frow.end {
        justify-content: flex-end;
        flex-wrap: wrap;
      }
      .chip.blue {
        background: rgba(91, 108, 255, 0.22);
        color: #c3cbff;
      }
      b.amber {
        color: #e0a33a;
      }
      .allwp {
        background: linear-gradient(90deg, rgba(91, 108, 255, 0.16), rgba(91, 108, 255, 0.04));
      }
      .rmshot {
        align-items: center;
        flex-wrap: wrap;
        gap: 18px;
      }
      .rmpic {
        position: relative;
        width: 150px;
        height: 250px;
        border-radius: 10px;
        overflow: hidden;
        flex: none;
        background: #0b0b0d;
        box-shadow: 0 0 0 3px #0b0b0d, 0 0 0 4px rgba(255, 255, 255, 0.14);
        display: grid;
        place-items: center;
        font-size: 11px;
        color: var(--secondary-text-color);
      }
      .rmpic img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
      .rmpic .at {
        position: absolute;
        right: 5px;
        bottom: 4px;
        font-size: 10px;
        background: rgba(0, 0, 0, 0.6);
        border-radius: 6px;
        padding: 1px 5px;
      }
      .hsel {
        margin-left: auto;
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 8px;
        padding: 6px 10px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13px;
        text-transform: none;
        letter-spacing: 0;
      }
      .rmgrid {
        display: grid;
        grid-template-columns: 110px 1fr 1fr;
        gap: 8px;
        align-items: center;
        padding: 8px 14px 0;
      }
      .rmgrid.rmhead {
        font-size: 11px;
        color: var(--secondary-text-color);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        padding-top: 12px;
      }
      .rmgrid select {
        min-width: 0;
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 9px 10px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13px;
      }
      .rmkey {
        display: flex;
        gap: 8px;
        align-items: center;
        font-size: 14px;
      }
      .rmkey i {
        width: 22px;
        height: 5px;
        border-radius: 3px;
        display: inline-block;
      }
      .rmkey b {
        font-size: 9px;
        letter-spacing: 0.06em;
        padding: 3px 5px;
        border-radius: 6px;
        background: #121214;
        border: 1px solid rgba(255, 255, 255, 0.14);
      }
      .shotrow {
        display: flex;
        gap: 18px;
        align-items: center;
        flex-wrap: wrap;
        padding: 14px;
      }
      .shotrow .rtext {
        flex: 1;
        min-width: 200px;
        gap: 10px;
        display: flex;
        flex-direction: column;
        align-items: flex-start;
      }
      .setrow {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
        padding: 12px 14px 0;
      }
      .seg {
        display: inline-flex;
        flex-wrap: wrap;
        background: rgba(255, 255, 255, 0.07);
        border-radius: 10px;
        padding: 3px;
        gap: 2px;
      }
      .seg button {
        border: 0;
        cursor: pointer;
        font: inherit;
        font-size: 13px;
        padding: 6px 11px;
        border-radius: 8px;
        background: transparent;
        color: var(--secondary-text-color);
      }
      .seg button.on {
        background: rgba(255, 255, 255, 0.18);
        color: #fff;
        font-weight: 600;
      }
      .btn.red {
        background: #5a1f22;
      }
      @media (max-width: 600px) {
        .pic {
          width: 110px;
          height: 62px;
        }
      }
    `],t([tp({attribute:!1})],tI.prototype,"hass",void 0),t([tp({type:Boolean})],tI.prototype,"narrow",void 0),t([tu()],tI.prototype,"_panels",void 0),t([tu()],tI.prototype,"_shots",void 0),t([tu()],tI.prototype,"_remotes",void 0),t([tu()],tI.prototype,"_waiting",void 0),t([tu()],tI.prototype,"_clients",void 0),t([tu()],tI.prototype,"_ver",void 0),t([tu()],tI.prototype,"_seenEver",void 0),t([tu()],tI.prototype,"_read",void 0),t([tu()],tI.prototype,"_sel",void 0),t([tu()],tI.prototype,"_forgetArm",void 0),t([tu()],tI.prototype,"_rsel",void 0),t([tu()],tI.prototype,"_wpe",void 0),t([tu()],tI.prototype,"_rmMapRoom",void 0),t([tu()],tI.prototype,"_rmActs",void 0),t([tu()],tI.prototype,"_note",void 0),tI=t([tc("proos-screens")],tI);let tj={lights:"Lights",climate:"Climate",access:"Access",security:"Security",irrigation:"Irrigation",cameras:"Cameras",media:"Media",music:"Music",heos:"HEOS"},tD=["lights","climate","access","security","irrigation","cameras","media","music"],tM=["lights","media","music"],tU=[["light","Lights"],["fan","Fans"],["climate","Climate"],["shade","Shades"],["vacuum","Vacuums"],["irrigation","Irrigation"]],tW="proos_on_now";class tq extends tl{willUpdate(){if(this.hass&&!this._first){this._first=!0;let t=new URLSearchParams(location.search),e=this.room||t.get("room"),s=this.onlyView||t.get("only");Promise.resolve(this._loadAll()).then(()=>{e&&this.hass.areas[e]&&(this._only="channels"===s?"channels":"shortcuts"===s?"shortcuts":"",this._open(new Event("open"),e))})}}updated(){document.title="shortcuts"===this._only?"App Shortcuts – ProOS":"channels"===this._only?"Channels – ProOS":"Rooms – ProOS"}disconnectedCallback(){super.disconnectedCallback(),this._hvTimer&&window.clearInterval(this._hvTimer)}async _core(t,e){let s=await this.hass.fetchWithAuth(`/api/proos/${t}`,{method:void 0===e?"GET":"POST",headers:{"Content-Type":"application/json"},body:void 0===e?void 0:JSON.stringify(e)}),i=await s.json().catch(()=>({}));if(!s.ok||i&&i.error)throw Error(i&&i.error||`ProOS Core answered ${s.status}`);return i}_say(t){this._note=t,window.setTimeout(()=>{this._note===t&&(this._note="")},4e3)}async _loadAll(){let[t,e,s]=await Promise.all([this._core("navcaps").catch(()=>({})),this._core("navconfig").catch(()=>({})),this._core("project").catch(()=>({areas:{}}))]);this._caps=t||{},this._cfg=e||{},this._project=s||{areas:{}}}_isSite(t){return(this.hass.areas[t]?.labels||[]).includes("dashboard_system")}_rooms(){let t=Object.values(this.hass.areas),e=t.filter(t=>this._isSite(t.area_id)),s=t.filter(t=>!this._isSite(t.area_id)).sort((t,e)=>t.name.localeCompare(e.name));return[...e,...s]}_shownByDefault(t){let e=this._cfg;if(!e||!e.home&&!e.areas)return!1;if(Array.isArray(e.offered))return!e.offered.includes(t);let s=[].concat(Array.isArray(e.home)?e.home:[]);return Object.values(e.areas||{}).forEach(t=>Array.isArray(t)&&s.push(...t)),!s.includes(t)}_fromOrder(t,e,s){let i=(t||[]).filter(t=>e.includes(t)),a=e.filter(t=>!i.includes(t));return[...i.map(t=>({page:t,on:!0})),...a.map(t=>({page:t,on:!!s&&this._shownByDefault(t)}))]}_offered(){let t=Object.keys(tj),e=Array.isArray(this._caps.home)&&this._caps.home.length?this._caps.home:t;return t.filter(t=>e.includes(t))}_navList(t){let e=this._cfg||{},s=this._offered();if(this._isSite(t))return this._fromOrder(Array.isArray(e.home)&&e.home.length?e.home:tD,s,!0);let i=this._caps.rooms&&Array.isArray(this._caps.rooms[t])&&this._caps.rooms[t]||s,a=!!(e.areas&&Array.isArray(e.areas[t])&&e.areas[t].length),o=a?e.areas[t]:tM.filter(t=>i.includes(t)).concat(i.filter(t=>!tM.includes(t)));return this._fromOrder(o,s,a).map(t=>o.includes(t.page)?t:{page:t.page,on:!!(t.on&&i.includes(t.page))})}async _saveNav(t,e){let s={...this._cfg||{}},i=this._offered(),a=this._isSite(t)?e:this._navList(this._rooms().find(t=>this._isSite(t.area_id))?.area_id||t),o={};this._rooms().filter(t=>!this._isSite(t.area_id)).forEach(s=>{o[s.area_id]=(s.area_id===t?e:this._navList(s.area_id)).filter(t=>t.on).map(t=>t.page)});let r={...s,home:(this._isSite(t)?e:a).filter(t=>t.on).map(t=>t.page),areas:o,offered:i,on_now:this._onNow()};try{await this._core("navconfig",r),this._cfg=r,this._reloadDash("navreload"),this._say("Saved — dashboards updating")}catch(t){this._say(t.message||"Not saved")}}_onNow(){let t=this._cfg&&this._cfg.on_now||{},e={};return tU.forEach(([s])=>{e[s]="boolean"==typeof t[s]?t[s]:"light"!==s}),e}async _toggleType(t){let e;try{e=await this._core("navconfig")}catch(t){this._say("Couldn't save");return}this._cfg=e;let s=this._onNow();s[t]=!s[t];try{await this._core("navconfig",{...e,on_now:s}),this._cfg={...e,on_now:s},this._reloadDash("navreload"),this._refreshPreview()}catch(t){this._say(t.message||"Couldn't save")}}async _reloadDash(t){try{await this.hass.callService("input_text","set_value",{value:`${t}||${Date.now()}`},{entity_id:"input_text.proos_dashboard_cmd"})}catch(t){}}async _scSupport(){try{let t=await this._core("shortcuts/support");this._support=t.platforms||[]}catch(t){this._support=[]}}async _scLearn(t,e){this._say("Reading the app off the device…");try{let s=await this._core(`shortcuts/${encodeURIComponent(t)}/learn`,{target:e});this._say(s.ok?s.said:s.error||"Couldn't read the device"),s.ok&&this._loadDevApps(t,e)}catch(t){this._say(t.message||"Couldn't read the device")}}_openBrand(t,e=""){let s=String(e).split(":")[0].trim();if(this._brandOpen===t&&!e){this._brandOpen="";return}this._brandOpen=t,this._brandAlias=e,this._brandQ=s,this._brandOut="",this._brandRes=null,this.updateComplete.then(()=>{let t=this.renderRoot.querySelector("#scb-name");t&&s&&(t.value=s),s&&this._brandSearch(s)})}async _brandKey(){if(null!==this._bfKey)return this._bfKey;try{let t=await this._core("apps/brands");this._bfKey=t&&t.brandfetch||""}catch(t){this._bfKey=""}return this._bfKey}_brandSearch(t){this._brandQ=t,window.clearTimeout(this._bfDeb),this._bfDeb=window.setTimeout(()=>this._brandSearchNow(),300)}async _brandSearchNow(){let t=this._brandQ.trim();if(t.length<2){this._brandRes=null;return}let e=await this._brandKey();if(!e){this._brandRes="Brand lookup isn't set up on this box — type the name and domain by hand below.";return}try{let s=await fetch(`https://api.brandfetch.io/v2/search/${encodeURIComponent(t)}?c=${encodeURIComponent(e)}`),i=await s.json();this._brandRes=Array.isArray(i)&&i.length?i.slice(0,8):"Nothing matched"}catch(t){this._brandRes="Couldn't reach the brand directory. Type the name and domain by hand below."}}_brandPick(t,e){let s=this.renderRoot.querySelector("#scb-name"),i=this.renderRoot.querySelector("#scb-domain");s&&(s.value=e),i&&(i.value=t),this._brandRes=`Picked ${e} — ${t}. Edit either field if it's wrong.`}async _brandAsk(){let t=t=>(this.renderRoot.querySelector("#"+t)?.value||"").trim(),e=t("scb-name"),s=t("scb-domain"),i=t("scb-ids").split(/[,\s]+/).filter(Boolean);if(!e){this._brandOut="Give it a name.";return}try{await this._core("apps/art/want",{name:e,domain:s,ids:i,alias:this._brandAlias||""}),this._brandOut=`${e} is on ProOS Connect’s list. Once Protech adds it, its name and tile reach this box within 10 minutes.`,this._brandAlias=""}catch(t){this._brandOut=t.message||"Could not send it."}}_renderBrand(){let t=this._brandRes;return B`<div class="brandbox">
      <div class="hint2">Search for the app</div>
      <div class="frow"><input placeholder="Start typing a brand name…" .value=${this._brandQ} @input=${t=>this._brandSearch(t.target.value)} /></div>
      ${"string"==typeof t?B`<div class="hint2">${t}</div>`:t?B`<div class="blist">
                ${t.map(t=>B`<button class="bpick" @click=${()=>this._brandPick(t.domain||"",t.name||t.domain||"")}>
                    ${t.icon?B`<img src=${t.icon} alt="" />`:B`<span class="noimg"></span>`}<span>${t.name||t.domain}</span><code>${t.domain||""}</code>
                  </button>`)}
              </div>
              <div class="hint2">One worldwide directory — check it's the Australian brand you meant before adding.</div>`:K}
      <div class="frow"><input id="scb-name" placeholder="App name" /><input id="scb-domain" placeholder="brand domain (e.g. stan.com.au)" /></div>
      <div class="frow"><input id="scb-ids" placeholder="device app id (optional) — com.stan.and, 3201907018807, mpa-webos…" /></div>
      <div class="hint2">No internet, or an app the directory doesn't know? Type the name and domain by hand — the search is the fast path, never the only path.</div>
      <div class="frow"><button class="btn small" @click=${this._brandAsk}>Ask ProOS Connect for This App</button></div>
      ${this._brandOut?B`<div class="hint2">${this._brandOut}</div>`:K}
    </div>`}_avDevices(t){let e=(this._project.areas||{})[t],s=[];if(!e)return s;let i=t=>this.hass.states[t]?.attributes.friendly_name||t;return e.display&&s.push({entity_id:e.display,name:i(e.display),is_display:!0}),(e.sources||[]).forEach(t=>{let a="string"==typeof t?t:t?.entity;a&&a.startsWith("media_player.")&&a!==e.display&&s.push({entity_id:a,name:i(a),is_display:!1})}),s}async _loadShortcuts(t){try{let e=await this._core(`shortcuts/${encodeURIComponent(t)}`);this._shortcuts={...this._shortcuts,[t]:e.shortcuts||[]}}catch(e){this._shortcuts={...this._shortcuts,[t]:[]}}}async _loadDevApps(t,e){this._devApps={...this._devApps,[e]:{loading:!0}};try{let s=await this._core(`shortcuts/${encodeURIComponent(t)}/apps?target=${encodeURIComponent(e)}`);this._devApps={...this._devApps,[e]:s}}catch(t){this._devApps={...this._devApps,[e]:{err:!0,apps:[]}}}}async _scAdd(t,e,s,i){this._say("Adding…");try{await this._core(`shortcuts/${encodeURIComponent(t)}/add`,{app:s,target:e,token:i}),await this._loadShortcuts(t),this._say("Added — tap its tile to test it")}catch(t){this._say(t.message||"Add failed")}}async _scRemove(t,e,s,i){t.stopPropagation();try{await this._core(`shortcuts/${encodeURIComponent(e)}/remove`,{app:s,target:i}),await this._loadShortcuts(e),this._say("Removed")}catch(t){this._say(t.message||"Not removed")}}async _scTest(t,e,s){this._say("Testing…");try{let i=await this._core(`shortcuts/${encodeURIComponent(t)}/test`,{app:e,target:s});this._say(i.ok?i.note||"Launched — check the screen":i.error||"Did not launch")}catch(t){this._say(t.message||"Did not launch")}}async _loadChannels(t){let e={lists:{},tuners:[],favs:[]};try{e.tuners=(await this._core("channels")).tuners||[]}catch(t){e.error="Could not reach ProOS Core"}for(let t of new Set(e.tuners.map(t=>t.list).filter(Boolean)))try{e.lists[t]=await this._core(`channels/${encodeURIComponent(t)}`)}catch(t){}try{e.favs=(await this._core(`areas/${encodeURIComponent(t)}/channels?all=1`)).favourites||[]}catch(t){e.favs=[]}e.area=t,this._chan=e}async _chFav(t,e,s,i,a,o=0){try{await this._core(`areas/${encodeURIComponent(t)}/channels`,{op:e,list:s,channel:i,device:a,step:o}),this._say("add"===e?"Added":"remove"===e?"Removed":"Moved"),this._loadChannels(t)}catch(t){this._say(t.message||"Not saved")}}_ents(t){return Object.values(this.hass.entities).filter(e=>(e.area_id||(e.device_id?this.hass.devices[e.device_id]?.area_id:void 0))===t&&!e.hidden&&!e.entity_category)}_checks(t,e){let s=this._ents(t),i=[],a=(t,e)=>(t.labels||[]).includes(e),o=s.filter(t=>t.entity_id.startsWith("media_player.")),r=s.some(t=>a(t,"proos_display")),n=s.some(t=>a(t,"proos_av")||a(t,"proos_display")||a(t,"proos_source"));s.length||i.push({t:`The ${e} has nothing in it yet`,s:"Add its devices, or remove the room — it shows as “Nothing here yet”."});let l=(this._project.areas||{})[t];return r&&!(l&&l.committed)&&i.push({t:`${e} AV not committed`,s:"It has a TV but no AV scenes yet — commit them in AV Setup."}),n&&o.filter(t=>!(t.labels||[]).some(t=>/^proos_(display|source|speaker|tvaudio|avswitch)$/.test(t))).forEach(t=>i.push({t:`${this.hass.states[t.entity_id]?.attributes.friendly_name||t.entity_id} isn’t in the ${e}’s AV setup`,s:"A player with no role here — hidden from the homeowner. Give it a role in AV Setup, or leave it hidden."})),{items:i,n:new Set(s.map(t=>t.device_id||`e:${t.entity_id}`)).size}}_openHv(){this._hv=!0,this._plugs=null,this._hvTimer&&window.clearInterval(this._hvTimer);let t=0;this._hvTimer=window.setInterval(()=>{(t++,!this._hv||t>80)?window.clearInterval(this._hvTimer):this._askPreview()&&window.clearInterval(this._hvTimer)},500)}_askPreview(){try{let t=this.shadowRoot?.querySelector("#hv-frame"),e=t?.contentWindow;if(e&&"function"==typeof e._nxPlugsIn){let t=e._nxPlugsIn(this._sel);if(Array.isArray(t))return this._plugs=t,!0}}catch(t){}return!1}_refreshPreview(){let t=this.shadowRoot?.querySelector("#hv-frame");t&&(t.src=t.src)}async _togglePlug(t){let e=this.hass.entities[t];if(!e)return;let s=Array.isArray(e.labels)?e.labels.slice():[],i=s.includes(tW);try{if(!i&&!this.hass.labels?.[tW])try{await this.hass.callWS({type:"config/label_registry/create",name:tW})}catch(t){}let e=i?s.filter(t=>t!==tW):s.concat([tW]);await this.hass.callWS({type:"config/entity_registry/update",entity_id:t,labels:e}),this._say(i?"Out of On Now":"In On Now"),this._reloadDash("reload"),this._refreshPreview()}catch(t){this._say("Couldn’t save")}}render(){return this.hass?this._sel&&this._only?this._renderOnly(this._sel,this._only):this._sel?this._renderRoom(this._sel):this._renderList():K}_tabs(){let t=(0,tP.proSectionTabs)(window.location.pathname);return t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}_renderList(){let t=this._rooms();return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Rooms</h1>
          <div class="sub">What the homeowner's dashboard shows, room by room</div>
        </div>
      </div>
      ${this._tabs()}
      <div class="list">
        ${t.map(t=>{let e=this._isSite(t.area_id)?"Home page · On Now":`${this._navList(t.area_id).filter(t=>t.on).length} icons`;return B`<a class="row" href="#" @click=${e=>this._open(e,t.area_id)}>
            <span class="rtext"><span class="rname">${t.name}</span><span class="rline">${e}</span></span>
            <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
          </a>`})}
      </div>
    </div>`}_open(t,e){t.preventDefault(),this._sel=e,this._hv=!1,this._chan=null,this._loadShortcuts(e),this._loadChannels(e);let s=this._avDevices(e);s.length&&(this._devSel={...this._devSel,[e]:this._devSel[e]||s[0].entity_id},this._loadDevApps(e,this._devSel[e])),this.scrollTop=0}_renderRoom(t){let e=this.hass.areas[t],i=e?.name||"Room",a=this._isSite(t),o=this._navList(t),r=this._avDevices(t),n={};return r.forEach(t=>{n[t.entity_id]=t.name}),B`<div class="page">
      <div class="top"><a class="pill" href="#" @click=${this._back}>‹ Rooms</a></div>
      <div class="titlerow"><div><h1>${i}</h1><div class="sub">${a?"The home page and On Now":"This room on the homeowner's dashboard"}</div></div></div>
      ${this._note?B`<div class="note">${this._note}</div>`:K}

      <div class="list">
        <a class="row" href="#" @click=${t=>{t.preventDefault(),this._openHv()}}>
          <span class="ricon blue"><ha-svg-icon .path=${"M12,9A3,3 0 0,1 15,12A3,3 0 0,1 12,15A3,3 0 0,1 9,12A3,3 0 0,1 12,9M12,4.5C17,4.5 21.27,7.61 23,12C21.27,16.39 17,19.5 12,19.5C7,19.5 2.73,16.39 1,12C2.73,7.61 7,4.5 12,4.5M3.18,12C4.83,15.36 8.24,17.5 12,17.5C15.76,17.5 19.17,15.36 20.82,12C19.17,8.64 15.76,6.5 12,6.5C8.24,6.5 4.83,8.64 3.18,12Z"}></ha-svg-icon></span>
          <span class="rtext"><span class="rname">Homeowner View</span><span class="rline">Exactly what the homeowner's ${i} page shows — live</span></span>
          <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
        </a>
      </div>

      <div class="head">Dashboard Icons</div>
      <div class="list">
        ${o.length?o.map((e,i)=>B`<div class="row">
                <span class="rtext"><span class="rname">${tj[e.page]||e.page}</span><span class="rline">${e.on?"Shown":"Hidden"}</span></span>
                <span class="mv">
                  <button ?disabled=${0===i} @click=${()=>this._move(t,o,i,-1)} title="Earlier"><ha-svg-icon .path=${"M15.41,16.58L10.83,12L15.41,7.41L14,6L8,12L14,18L15.41,16.58Z"}></ha-svg-icon></button>
                  <button ?disabled=${i===o.length-1} @click=${()=>this._move(t,o,i,1)} title="Later"><ha-svg-icon .path=${s}></ha-svg-icon></button>
                </span>
                <button class="tog ${e.on?"on":""}" @click=${()=>this._toggleIcon(t,o,i)} aria-label="Show ${tj[e.page]}"></button>
              </div>`):B`<div class="empty">No dashboard pages available yet.</div>`}
      </div>

      ${a?K:B`${this._renderShortcuts(t)}
            ${this._renderChannels(t)}`}
      ${this._hv?this._renderHv(t,i,a):K}
    </div>`}_renderOnly(t,e){let s=this.hass.areas[t]?.name||"Room";return B`<div class="page">
      <div class="top"><a class="pill" href="#" @click=${t=>{t.preventDefault(),history.back()}}>‹ ${s}</a></div>
      <div class="titlerow"><div><h1>${"shortcuts"===e?"App Shortcuts":"Channels"}</h1><div class="sub">${s}</div></div></div>
      ${this._note?B`<div class="note">${this._note}</div>`:K}
      ${"shortcuts"===e?this._renderShortcuts(t):!this._chan||this._chan.area!==t?B`<div class="list"><div class="empty">Reading…</div></div>`:this._renderChannels(t)===K?B`<div class="list"><div class="empty">No TV in ${s} takes channels.</div></div>`:this._renderChannels(t)}
    </div>`}_renderShortcuts(t){let e=this._shortcuts[t],s=this._avDevices(t),i=this._devSel[t],a=i?this._devApps[i]:void 0,o=new Set((e||[]).filter(t=>t.target===i).map(t=>t.app)),r={};return s.forEach(t=>{r[t.entity_id]=t.name}),B`<div class="head">${this._only?"":"App Shortcuts"}<button class="lnk" @click=${this._scSupport}>Supported Brands</button></div>
            ${this._support?B`<div class="list form">
                  ${this._support.length?this._support.map(t=>B`<div class="hint2"><b>${t.brand}</b> · ${t.status}<br />${t.note}</div>`):B`<div class="hint2">Support list unavailable.</div>`}
                  <div class="frow"><button class="btn quiet small" @click=${()=>{this._support=null}}>Close</button></div>
                </div>`:K}
            <div class="list form">
              ${void 0===e?B`<div class="empty">Loading…</div>`:e.length?B`<div class="grid">
                      ${e.map(e=>B`<div class="tile" @click=${()=>this._scTest(t,e.app,e.target)} title="Tap to test on the device">
                          <button class="x" @click=${s=>this._scRemove(s,t,e.app,e.target)} title="Remove">×</button>
                          <div class="ico" style=${`background-image:url('/api/proos/apps/art/tile/${encodeURIComponent(e.app)}.png')`}></div>
                          <div class="nm">${e.name||e.app}</div>
                          <div class="tg">${r[e.target]||e.target}</div>
                        </div>`)}
                    </div>`:B`<div class="empty">No app shortcuts yet</div>`}
              ${s.length?B`<div class="hint2">Add a shortcut</div>
                    <div class="frow">
                      <select @change=${e=>{let s=e.target.value;this._devSel={...this._devSel,[t]:s},this._loadDevApps(t,s)}}>
                        ${s.map(t=>B`<option value=${t.entity_id} ?selected=${t.entity_id===i}>${t.name}${t.is_display?" (display)":""}</option>`)}
                      </select>
                    </div>
                    ${!a||a.loading?B`<div class="hint2">Reading what this device has…</div>`:a.err?B`<div class="hint2">Couldn't read this device's apps. <button class="lnk" @click=${()=>this._loadDevApps(t,i)}>Try Again</button></div>`:B`${({published:"From the device",remembered:"From the device (last time it said)",learned:"Learned from the device",library:"ProOS Samsung ids (this TV doesn't list its apps)"})[a.source]&&(a.apps||[]).length?B`<div class="hint2">${({published:"From the device",remembered:"From the device (last time it said)",learned:"Learned from the device",library:"ProOS Samsung ids (this TV doesn't list its apps)"})[a.source]} · ${(a.apps||[]).length} app${1===(a.apps||[]).length?"":"s"}</div>`:K}
                            ${a.note?B`<div class="hint2">${a.note}</div>`:K}
                            <div class="grid">
                              ${(a.apps||[]).map(e=>B`<div class="tile ${o.has(e.app)?"added":""}" @click=${()=>!o.has(e.app)&&this._scAdd(t,i,e.app,e.token)}>
                                  ${e.tile?B`<div class="ico" style=${`background-image:url('/api/proos/apps/art/tile/${encodeURIComponent(e.app)}.png')`}></div>`:B`<div class="ico word">${e.name}</div>`}
                                  <div class="nm">${e.name}</div>
                                  ${"manual"===e.method?B`<div class="tg" title="No proven link opens this app on Android TV yet — the tile turns the room on and says to use the box's remote">Room only</div>`:K}
                                  <div class="tg">
                                    ${o.has(e.app)?"Added":e.tile?"Tap to add":B`<button class="lnk" @click=${s=>{s.stopPropagation(),this._openBrand(t,e.word||e.name)}}>Get Artwork</button>`}
                                  </div>
                                </div>`)}
                            </div>
                            ${(a.unlaunchable||[]).length?B`<div class="hint2">On the TV, but ProOS has no Samsung id to open them yet: ${a.unlaunchable.join(" · ")}</div>`:K}
                            ${("androidtv_remote"===a.platform||"androidtv"===a.platform)&&(a.apps||[]).some(t=>"manual"===t.method)?B`<div class="hint2">“Room only” apps have no proven link on Android TV yet — their tile turns the room on and says to open the app with the box’s remote. The first time an app opens, the box may ask which app to use: choose the app, then Always.</div>`:K}
                            ${"androidtv_remote"===a.platform||"androidtv"===a.platform?B`<div class="frow"><button class="btn quiet small" @click=${()=>this._scLearn(t,i)}>Learn from Device</button></div>`:K}`}
                    <div class="frow"><button class="lnk" @click=${()=>this._openBrand(t)}>App not listed?</button></div>
                    ${this._brandOpen===t?this._renderBrand():K}`:B`<div class="hint2">Save the room's display in AV Setup first, then add shortcuts.</div>`}
            </div>`}_renderChannels(t){let e=this._chan;if(!e||e.area!==t)return K;let s=this._avDevices(t),i=new Set(e.tuners.map(t=>t.entity_id)),a=s.filter(t=>i.has(t.entity_id)).map(t=>({...t,...e.tuners.find(e=>e.entity_id===t.entity_id)}));return a.length?B`<div class="head">${this._only?"":"Channels"}</div>
      <div class="list form">
        ${a.map(s=>{let i=s.list&&e.lists[s.list];if(!i)return B`<div class="hint2"><b>${s.name}</b> — not on a channel list yet. Make one in Channels.</div>`;let a=(e.favs||[]).filter(t=>t.device===s.entity_id&&t.list===s.list&&!t.missing),o=new Set(a.map(t=>t.channel)),r=(i.channels||[]).filter(t=>t.confirmed&&t.shown&&!o.has(t.id)),n=(i.channels||[]).filter(t=>!t.confirmed).length;return B`<div class="hint2"><b>${s.name}</b> · ${i.name}</div>
            <div class="hint2">Favourites · ${a.length}</div>
            ${a.length?B`<div class="grid">
                  ${a.map((e,i)=>B`<div class="tile ${e.confirmed&&e.shown?"":"off"}">
                      <button class="x" @click=${()=>this._chFav(t,"remove",s.list,e.channel,s.entity_id)} title="Remove">×</button>
                      ${this._chTile(e)}
                      <div class="nm">${e.name}</div>
                      <div class="mv2">
                        ${i?B`<button @click=${()=>this._chFav(t,"move",s.list,e.channel,s.entity_id,-1)}>‹</button>`:B`<span></span>`}
                        ${i<a.length-1?B`<button @click=${()=>this._chFav(t,"move",s.list,e.channel,s.entity_id,1)}>›</button>`:B`<span></span>`}
                      </div>
                    </div>`)}
                </div>`:B`<div class="empty">No favourite channels yet</div>`}
            <div class="hint2">From the list · confirmed channels</div>
            ${r.length?B`<div class="grid">
                  ${r.map(e=>B`<div class="tile" @click=${()=>this._chFav(t,"add",s.list,e.id,s.entity_id)}>
                      ${this._chTile(e)}
                      <div class="nm">${e.name}</div>
                      <div class="tg">Tap to add</div>
                    </div>`)}
                </div>`:B`<div class="empty">
                  ${!(i.channels||[]).length?"This list has no channels yet.":!(i.channels||[]).some(t=>t.confirmed)?"No channel in the list has been confirmed on the TV yet.":!(i.channels||[]).some(t=>t.confirmed&&t.shown)?"Every confirmed channel is hidden from the dashboards.":"Every confirmed channel is already a favourite."}
                </div>`}
            ${n?B`<div class="hint2">${n} ${1===n?"channel is":"channels are"} still To Check in the list, so not offered here.</div>`:K}`})}
      </div>`:K}_chTile(t){return t.logo_tile?B`<div class="ico" style=${`background-image:url('/api/proos/apps/art/tile/${encodeURIComponent(t.logo_tile)}.png')`}></div>`:B`<div class="ico word"><b>${t.number}</b>&nbsp;${t.name}</div>`}_move(t,e,s,i){let a=e.slice(),o=s+i;[a[s],a[o]]=[a[o],a[s]],this._saveNav(t,a)}_toggleIcon(t,e,s){let i=e.map((t,e)=>e===s?{...t,on:!t.on}:t);this._saveNav(t,i)}_renderHv(t,e,s){let i=this._checks(t,e),a=this._onNow(),o=`/static/proos/dashboard.html?nxview=${encodeURIComponent(t)}`;return B`<div class="hv" @click=${t=>t.target===t.currentTarget&&(this._hv=!1)}>
      <div class="hvcard">
        <button class="hvx" @click=${()=>this._hv=!1} aria-label="Close">×</button>
        <iframe id="hv-frame" title="Homeowner View" src=${o}></iframe>
        <div class="hvside">
          <h2>${e}</h2>
          <div class="hint2">Exactly what the homeowner’s ${e} page shows — live, and it fills itself from what is in the room. Nothing can be sent from this preview.</div>
          <div class="head">Setting Up</div>
          ${i.items.map(t=>B`<div class="hvrow"><span class="dot"></span><div><b>${t.t}</b><small>${t.s}</small></div></div>`)}
          <div class="hvrow">
            <span class="dot ok"></span>
            <div><b>${i.items.length?"Everything else here is set up":"Everything here is set up"}</b><small>${i.n} ${1===i.n?"device":"devices"} in the room</small></div>
          </div>
          ${s||this._plugs&&this._plugs.length?B`<div class="head">On Now</div>
                ${s?tU.map(([t,e])=>B`<div class="hvrow"><div><b>${e}</b></div><button class="tog ${a[t]?"on":""}" @click=${()=>this._toggleType(t)} aria-label="Show ${e} in On Now"></button></div>`):K}
                ${(this._plugs||[]).map(t=>{let e=this.hass.entities[t.lead],s=!!e&&(e.labels||[]).includes(tW);return B`<div class="hvrow">
                    <div><b>${t.name}</b><small>${s?"Shows in On Now when it is on":"Not in On Now"}</small></div>
                    <button class="tog ${s?"on":""}" @click=${()=>this._togglePlug(t.lead)}></button>
                  </div>`})}`:K}
        </div>
      </div>
    </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._sel=null,this._only="",this._note="",this._caps={},this._cfg=null,this._project={areas:{}},this._shortcuts={},this._devApps={},this._devSel={},this._support=null,this._brandOpen="",this._brandQ="",this._brandRes=null,this._brandOut="",this._brandAlias="",this._bfKey=null,this._chan=null,this._hv=!1,this._plugs=null,this._first=!1,this._back=t=>{t.preventDefault(),this._sel=null,this._hv=!1}}}tq.styles=[tA,d`
      .note {
        margin: 0 0 12px;
        padding: 10px 14px;
        border-radius: 12px;
        background: rgba(77, 99, 255, 0.14);
        font-size: 14px;
      }
      .chev {
        color: var(--secondary-text-color);
        flex: none;
      }
      .lnk {
        border: 0;
        background: none;
        color: #8fa0ff;
        font: inherit;
        font-size: 13px;
        cursor: pointer;
        padding: 0;
        margin-left: auto;
        text-transform: none;
        letter-spacing: 0;
      }
      .head .lnk {
        float: right;
      }
      .brandbox input {
        flex: 1;
        min-width: 0;
        box-sizing: border-box;
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13px;
      }
      .brandbox {
        margin: 10px 14px 0;
        padding: 4px 0 12px;
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 12px;
      }
      .blist {
        display: flex;
        flex-direction: column;
        gap: 4px;
        max-height: 210px;
        overflow: auto;
        padding: 8px 14px 0;
      }
      .bpick {
        display: flex;
        align-items: center;
        gap: 8px;
        text-align: left;
        background: rgba(255, 255, 255, 0.04);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 9px;
        padding: 7px 9px;
        cursor: pointer;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13px;
      }
      .bpick img,
      .bpick .noimg {
        width: 22px;
        height: 22px;
        border-radius: 5px;
        object-fit: contain;
        background: #fff;
      }
      .bpick code {
        margin-left: auto;
        font-size: 11px;
        color: var(--secondary-text-color);
      }
      .hint2 {
        font-size: 13px;
        color: var(--secondary-text-color);
        padding: 12px 14px 0;
      }
      .form {
        padding-bottom: 12px;
      }
      .frow {
        display: flex;
        gap: 8px;
        padding: 10px 14px 0;
      }
      .frow select {
        flex: 1;
        min-width: 0;
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 14px;
      }
      .mv {
        display: flex;
        gap: 4px;
        flex: none;
      }
      .mv button {
        width: 32px;
        height: 32px;
        border: 0;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.08);
        color: var(--primary-text-color);
        cursor: pointer;
        display: grid;
        place-items: center;
      }
      .mv button[disabled] {
        opacity: 0.3;
        cursor: default;
      }
      .tog {
        position: relative;
        width: 46px;
        height: 28px;
        flex: none;
        border: 0;
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.16);
        cursor: pointer;
      }
      .tog::after {
        content: "";
        position: absolute;
        top: 3px;
        left: 3px;
        width: 22px;
        height: 22px;
        border-radius: 50%;
        background: #fff;
        transition: left 0.15s;
      }
      .tog.on {
        background: #2f4bff;
      }
      .tog.on::after {
        left: 21px;
      }
      .grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
        gap: 10px;
        padding: 12px 14px 0;
      }
      .tile {
        position: relative;
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.05);
        padding: 8px;
        cursor: pointer;
        text-align: center;
      }
      .tile.added,
      .tile.off {
        opacity: 0.5;
      }
      .ico {
        aspect-ratio: 5 / 3;
        border-radius: 10px;
        background: #0c0d10 center / cover no-repeat;
      }
      .ico.word {
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 13px;
        color: var(--secondary-text-color);
        background: #20232c;
      }
      .nm {
        font-size: 13px;
        font-weight: 600;
        margin-top: 6px;
      }
      .tg {
        font-size: 11px;
        color: var(--secondary-text-color);
      }
      .x {
        position: absolute;
        top: 4px;
        right: 4px;
        width: 22px;
        height: 22px;
        border-radius: 11px;
        border: 0;
        background: rgba(0, 0, 0, 0.6);
        color: #fff;
        cursor: pointer;
        z-index: 1;
      }
      .mv2 {
        display: flex;
        justify-content: space-between;
      }
      .mv2 button {
        border: 0;
        background: transparent;
        color: var(--primary-text-color);
        cursor: pointer;
        font-size: 16px;
      }
      .hv {
        position: fixed;
        inset: 0;
        z-index: 20;
        background: rgba(0, 0, 0, 0.6);
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 20px;
      }
      .hvcard {
        position: relative;
        display: flex;
        gap: 20px;
        max-width: 980px;
        width: 100%;
        max-height: 100%;
        background: #14151a;
        border-radius: 22px;
        padding: 20px;
        box-sizing: border-box;
      }
      .hvcard iframe {
        width: 390px;
        height: min(760px, calc(100vh - 80px));
        border: 0;
        border-radius: 18px;
        flex: none;
        background: #000;
      }
      .hvside {
        flex: 1;
        min-width: 0;
        overflow-y: auto;
      }
      .hvside h2 {
        margin: 0;
        font-size: 24px;
      }
      .hvx {
        position: absolute;
        top: 10px;
        right: 12px;
        width: 32px;
        height: 32px;
        border-radius: 16px;
        border: 0;
        background: rgba(255, 255, 255, 0.1);
        color: #fff;
        font-size: 18px;
        cursor: pointer;
      }
      .hvrow {
        display: flex;
        align-items: center;
        gap: 10px;
        justify-content: space-between;
        padding: 10px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
      }
      .hvrow > div {
        flex: 1;
        min-width: 0;
      }
      .hvrow small {
        display: block;
        color: var(--secondary-text-color);
        font-size: 12px;
        margin-top: 2px;
      }
      .dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: #e3a23c;
        flex: none;
      }
      .dot.ok {
        background: #3ec77e;
      }
      @media (max-width: 760px) {
        .hvcard {
          flex-direction: column;
          overflow-y: auto;
        }
        .hvcard iframe {
          width: 100%;
          height: 60vh;
        }
      }
    `],t([tp({attribute:!1})],tq.prototype,"hass",void 0),t([tp({type:Boolean})],tq.prototype,"narrow",void 0),t([tu()],tq.prototype,"_sel",void 0),t([tu()],tq.prototype,"_only",void 0),t([tp()],tq.prototype,"room",void 0),t([tp()],tq.prototype,"onlyView",void 0),t([tu()],tq.prototype,"_note",void 0),t([tu()],tq.prototype,"_caps",void 0),t([tu()],tq.prototype,"_cfg",void 0),t([tu()],tq.prototype,"_project",void 0),t([tu()],tq.prototype,"_shortcuts",void 0),t([tu()],tq.prototype,"_devApps",void 0),t([tu()],tq.prototype,"_devSel",void 0),t([tu()],tq.prototype,"_support",void 0),t([tu()],tq.prototype,"_brandOpen",void 0),t([tu()],tq.prototype,"_brandQ",void 0),t([tu()],tq.prototype,"_brandRes",void 0),t([tu()],tq.prototype,"_brandOut",void 0),t([tu()],tq.prototype,"_chan",void 0),t([tu()],tq.prototype,"_hv",void 0),t([tu()],tq.prototype,"_plugs",void 0),tq=t([tc("proos-dash-rooms")],tq);let tB={fta:"FTA",foxtel:"FOX",fetch:"FETCH",other:"TV"};class tF extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="Channels – ProOS"}async _get(t){return(await this.hass.fetchWithAuth(`/api/proos/${t}`)).json()}async _post(t,e){let s=await this.hass.fetchWithAuth(`/api/proos/${t}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(e||{})}),i={};try{i=await s.json()}catch(t){}return s.ok||i.error||(i.error=`ProOS Core answered ${s.status}`),i}_say(t){this._note=t,window.setTimeout(()=>{this._note===t&&(this._note="")},4e3)}async _load(){try{this._data=await this._get("channels")}catch(t){this._data={error:"Could not reach ProOS Core"}}if("edit"===this._view&&this._lid)try{this._list=await this._get(`channels/${encodeURIComponent(this._lid)}`)}catch(t){this._list=null}}_tvName(t){let e=(this._data&&this._data.tuners||[]).find(e=>e.entity_id===t);return e?e.name:t}_tile(t,e=""){return t&&t.logo_tile?B`<span class="lg ${e} logo"><img alt="" src=${`/api/proos/apps/art/tile/${encodeURIComponent(t.logo_tile)}.png`} /></span>`:B`<span class="lg ${e}"><b>${t.number}</b><i>${t.name}</i></span>`}render(){if(!this.hass)return K;let t=this._data,e=(0,tP.proSectionTabs)(window.location.pathname),s=B`<div class="top">
        ${"lists"===this._view?B`<button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>`:B`<a class="pill" href="#" @click=${this._back}>‹ Channels</a>`}
      </div>
      <div class="titlerow">
        <div>
          <h1>${"edit"===this._view&&this._list?this._list.name:"new"===this._view?"New Channel List":"Channels"}</h1>
          <div class="sub">
            ${"edit"===this._view&&this._list?`${this._list.count} channels \xb7 ${this._list.confirmed} confirmed \xb7 ${(this._list.used_by||[]).length?`used by ${this._list.used_by.map(t=>this._tvName(t)).join(", ")}`:"not used by a TV yet"}`:"lists"===this._view?"One list per TV service in the house":""}
          </div>
        </div>
      </div>
      ${"lists"===this._view&&e&&e.length?B`<div class="tabs">${e.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._note?B`<div class="note">${this._note}</div>`:K}`;return t?t.error?B`<div class="page">${s}<div class="list"><div class="empty">${t.error}</div></div></div>`:B`<div class="page">
      ${s} ${"new"===this._view?this._renderNew():"edit"===this._view?this._renderEdit():this._renderLists()}
    </div>`:B`<div class="page">${s}<div class="list"><div class="empty">Loading…</div></div></div>`}_renderLists(){let t=this._data.lists||[];return B`${this._undo?B`<div class="note">${this._undo.name} deleted. <button class="btn small" @click=${this._undoRemove}>Undo</button></div>`:K}
      <div class="cards">
        ${t.map(t=>B`<button class="card" @click=${()=>this._openList(t.id)}>
            <div class="ctop">
              <span class="badge s-${t.service}">${tB[t.service]||"TV"}</span>
              <div><div class="t1">${t.name}</div><div class="t2">${t.count} channels · ${t.confirmed} confirmed</div></div>
            </div>
            <div>
              ${t.to_check?B`<span class="chip amber">${t.to_check} to check</span>`:t.count?B`<span class="chip green">All confirmed</span>`:B`<span class="chip">Empty</span>`}
            </div>
            <div class="t2">${(t.used_by||[]).length?`Used by ${t.used_by.map(t=>this._tvName(t)).join(", ")}`:"Not used by a TV yet"}</div>
          </button>`)}
        <button class="card new" @click=${this._new}>
          <div class="t1">+ New Channel List</div>
          <div class="t2">Free-to-air, Foxtel, Fetch TV or other</div>
        </button>
      </div>`}_openList(t){this._view="edit",this._lid=t,this._sel=null,this._q="",this._filter="all",this._ask=null,this._list=null,this._load()}_renderNew(){let t=this._data,e=t.services||{},s=(t.starts||[]).filter(t=>t.service===this._svc);return B`<div class="head">What Is It For</div>
      <div class="list form">
        <div class="frow">
          <div class="seg">
            ${["fta","foxtel","fetch","other"].map(t=>B`<button class=${this._svc===t?"on":""} @click=${()=>this._svc=t}>${e[t]||t}</button>`)}
          </div>
        </div>
      </div>
      <div class="head">Used By</div>
      <div class="list form">
        <div class="frow chips">
          ${(t.tuners||[]).length?(t.tuners||[]).map(t=>{let e=!!t.list,s=this._used.includes(t.entity_id);return B`<button class="chipbtn ${s?"on":""}" ?disabled=${e} @click=${()=>this._useNew(t.entity_id)}>
                  ${t.name}${e?" · uses another list":""}
                </button>`}):B`<span class="t2">No TV takes a channel number</span>`}
        </div>
        ${"fta"!==this._svc?B`<div class="hint2">ProOS can’t send a channel number to a ${e[this._svc]||""} box yet. The list can still be built now; its page comes later.</div>`:K}
      </div>
      <div class="head">Start From</div>
      <div class="list form">
        <div class="frow chips">
          ${s.map(t=>B`<button class="btn blue" @click=${()=>this._create("proos",t.region)}>Use ProOS’s ${t.region} List · ${t.count}</button>`)}
          <button class="btn" @click=${()=>this._create("empty","")}>Start Empty</button>
        </div>
        ${!s.length?B`<div class="hint2">ProOS has no starting list for this yet.</div>`:K}
        <div class="hint2">
          Every channel in ProOS’s starting list begins as To Check. Nothing reaches the dashboards or voice until it has been checked on the TV:
          Send puts the number on the TV, you look, then Confirm.
        </div>
      </div>`}_useNew(t){this._used=this._used.includes(t)?this._used.filter(e=>e!==t):[...this._used,t]}async _create(t,e){let s=await this._post("channels/new",{service:this._svc,region:e||"",used_by:this._used,start:t});s.error?this._say(s.error):(this._say(`Created ${s.list.name}`),this._openList(s.list.id))}_rows(){let t=this._list;if(!t)return[];let e=this._q.trim().toLowerCase();return(t.channels||[]).filter(t=>("all"===this._filter||"check"===this._filter&&!t.confirmed||"hidden"===this._filter&&!t.shown)&&(!e||0===t.number.indexOf(e)||t.name.toLowerCase().includes(e)||(t.aka||[]).some(t=>t.toLowerCase().includes(e))))}_renderEdit(){let t=this._list;if(!t)return B`<div class="list"><div class="empty">Loading…</div></div>`;if(t.error)return B`<div class="list"><div class="empty">${t.error}</div></div>`;let e=this._data.lists||[],s=this._rows();return B`<div class="head">Used By</div>
      <div class="list form">
        <div class="frow chips">
          ${(this._data.tuners||[]).length?(this._data.tuners||[]).map(s=>{let i=(t.used_by||[]).includes(s.entity_id),a=s.list&&s.list!==t.id?e.find(t=>t.id===s.list):null;return B`<button class="chipbtn ${i?"on":""}" ?disabled=${!!(s.list&&s.list!==t.id)} @click=${()=>this._listUse(s.entity_id)}>
                  ${s.name}${s.list&&s.list!==t.id?` \xb7 uses ${a?a.name:"another list"}`:""}
                </button>`}):B`<span class="t2">No TV takes a channel number</span>`}
        </div>
      </div>
      <div class="tools">
        <input class="q" placeholder="Search by name or number" .value=${this._q} @input=${t=>this._q=t.target.value} />
        <div class="seg">
          ${[["all",`All ${t.count}`],["check",`To Check ${t.to_check}`],["hidden",`Hidden ${t.hidden}`]].map(([t,e])=>B`<button class=${this._filter===t?"on":""} @click=${()=>this._filter=t}>${e}</button>`)}
        </div>
        <button class="btn" @click=${()=>this._select("__new")}>+ Add Channel</button>
      </div>
      <div class="split">
        <div class="list tbl">
          ${s.length?s.map(t=>B`<div class="row ${this._sel===t.id?"sel":""}" @click=${()=>this._select(t.id)}>
                  ${this._tile(t,"s")}
                  <span class="no">${t.number}</span>
                  <span class="rtext"
                    ><span class="rname">${t.name}</span>${(t.aka||[]).length?B`<span class="rline">Also called: ${t.aka.join(", ")}</span>`:K}</span
                  >
                  <span class="chip">${t.type}</span>
                  ${t.shown?K:B`<span class="chip">Hidden</span>`}
                  ${t.confirmed?B`<span class="chip green">Confirmed</span>`:B`<span class="chip amber">To Check</span>`}
                </div>`):B`<div class="empty">${(t.channels||[]).length?"No channel matches.":"No channels yet. Add the first one."}</div>`}
        </div>
        <div class="list side">${this._renderSide()}</div>
      </div>
      <div class="foot">
        ${this._ask&&"list"===this._ask.kind?B`<span>Delete this list?</span><button class="btn red" @click=${this._removeList}>Delete</button><button class="btn" @click=${()=>this._ask=null}>Keep</button>`:B`<button class="btn" @click=${()=>this._ask={kind:"list"}}>Delete This List</button>`}
      </div>`}_select(t){this._sel=t,this._ask=null;let e=this._list,s="__new"===t?null:(e.channels||[]).find(e=>e.id===t);this._type=s?s.type:"General"}_renderSide(){let t=this._list;if(!this._sel)return B`<div class="empty">Choose a channel to check or change it.</div>`;let e="__new"===this._sel,s=e?{number:"",name:"",aka:[],type:"General",shown:!0}:(t.channels||[]).find(t=>t.id===this._sel);if(!s)return B`<div class="empty">That channel has gone.</div>`;let i=this._data.types||["General"],a=t.used_by||[];return B`<div class="sidein">
      <div class="shead">
        <b>${e?"New Channel":"Channel"}</b>
        ${s.confirmed?B`<span class="chip green">Confirmed on ${this._tvName(s.confirmed.on)} · ${new Date(1e3*s.confirmed.at).toLocaleDateString()}${s.confirmed.by?` \xb7 ${s.confirmed.by}`:""}</span>`:e?K:B`<span class="chip amber">To Check</span>`}
      </div>
      <div class="face">
        ${this._tile(s,"l")}
        <div class="t2">
          ${s.logo_tile?"This channel’s logo comes from ProOS Connect.":"No logo yet. Channel logos are added on ProOS Connect (App Tiles › Channels) and reach every box within 10 minutes."}
        </div>
      </div>
      <div class="two">
        <label>Number<input id="ch-no" inputmode="numeric" maxlength="4" .value=${s.number} /></label>
        <label>Name<input id="ch-nm" maxlength="60" .value=${s.name} /></label>
      </div>
      <label>Also Called (for voice)<input id="ch-aka" placeholder="ABC, the ABC" .value=${(s.aka||[]).join(", ")} /></label>
      <div class="lbl">Type</div>
      <div class="seg wrap">${i.map(t=>B`<button class=${this._type===t?"on":""} @click=${()=>this._type=t}>${t}</button>`)}</div>
      <label class="chk"><input type="checkbox" id="ch-shown" ?checked=${s.shown} /> Shown on dashboards<span class="t2">Hidden channels stay for voice and typed numbers</span></label>
      <div class="acts">
        <button class="btn blue" @click=${this._save}>${e?"Add Channel":"Save"}</button>
        ${e?K:this._ask&&"rm"===this._ask.kind?B`<span>Remove ${s.name}?</span><button class="btn red" @click=${this._remove}>Remove</button><button class="btn" @click=${()=>this._ask=null}>Keep</button>`:B`<button class="btn" @click=${()=>this._ask={kind:"rm"}}>Remove</button>`}
        ${s.confirmed?B`<button class="btn" @click=${this._unconfirm}>Mark To Check</button>`:K}
      </div>
      ${e?K:a.length?a.map(t=>{let e=this._ask&&"off"===this._ask.kind&&this._ask.dev===t,i=this._sent[`${s.id}|${t}|${s.number}`];return B`<div class="test">
                <div class="rtext">
                  <span class="rname">${this._tvName(t)}</span>
                  <span class="rline"
                    >${e?"The TV is off. Sending turns it on.":s.confirmed?i?`Sent ${s.number} to test this TV.`:`Puts ${s.number} on the TV to test it.`:i?`Sent ${s.number}. Look at the TV, then confirm.`:`Puts ${s.number} on the TV so you can check it.`}</span
                  >
                </div>
                ${e?B`<button class="btn" @click=${()=>this._send(t,!0)}>Send Anyway</button><button class="btn" @click=${()=>this._ask=null}>Cancel</button>`:B`<button class="btn" @click=${()=>this._send(t,!1)}>Send</button>
                      ${s.confirmed?K:B`<button class="btn blue" ?disabled=${!i} @click=${()=>this._confirm(t)}>Confirm</button>`}`}
              </div>`}):B`<div class="hint2">No TV uses this list yet</div>`}
      <div class="hint2">A changed number goes back to To Check, because the TV was checked on the old one. Type is what “put on the news” uses.</div>
    </div>`}_form(){let t=t=>this.shadowRoot.getElementById(t);return{number:(t("ch-no").value||"").trim(),name:(t("ch-nm").value||"").trim(),aka:t("ch-aka").value||"",type:this._type,shown:!!t("ch-shown").checked}}async _listUse(t){let e=this._list,s=(e.used_by||[]).slice(),i=s.indexOf(t);i>=0?s.splice(i,1):s.push(t);let a=await this._post(`channels/${encodeURIComponent(e.id)}/used_by`,{used_by:s});a.error?this._say(a.error):(this._say(`${i>=0?"Taken off":"Added"}: ${this._tvName(t)}`),this._load())}_tvOff(t){let e=this.hass.states[t];return!e||["off","unavailable","standby"].includes(e.state)}async _send(t,e){let s=(this._list.channels||[]).find(t=>t.id===this._sel);if(!s)return;if(!e&&this._tvOff(t)){this._ask={kind:"off",dev:t};return}this._ask=null;let i=await this._post(`channels/${encodeURIComponent(this._lid)}/send`,{channel:s.id,device:t});i.error?this._say(i.error):(this._sent={...this._sent,[`${s.id}|${t}|${s.number}`]:Date.now()},this._say(`Sent ${s.number} to ${this._tvName(t)}`))}async _confirm(t){let e=await this._post(`channels/${encodeURIComponent(this._lid)}/confirm`,{channel:this._sel,device:t});e.error?this._say(e.error):(this._say("Confirmed"),this._load())}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._view="lists",this._data=null,this._list=null,this._lid=null,this._sel=null,this._q="",this._filter="all",this._svc="fta",this._used=[],this._ask=null,this._undo=null,this._sent={},this._note="",this._type="General",this._first=!1,this._back=t=>{t.preventDefault(),this._view="lists",this._ask=null,this._load()},this._new=()=>{this._view="new",this._svc="fta",this._used=[]},this._save=async()=>{let t,e=this._form(),s=encodeURIComponent(this._lid);("__new"===this._sel?(t=await this._post(`channels/${s}/add`,e)).error||(this._sel=t.channel.id):t=await this._post(`channels/${s}/update`,{channel:this._sel,fields:e}),t.error)?this._say(t.error):(this._say(t.channel&&!t.channel.confirmed&&"__new"!==this._sel?"Saved · To Check":"Saved"),this._ask=null,this._load())},this._remove=async()=>{let t=await this._post(`channels/${encodeURIComponent(this._lid)}/remove`,{channel:this._sel});t.error?this._say(t.error):(this._sel=null,this._ask=null,this._say("Removed"),this._load())},this._unconfirm=async()=>{let t=await this._post(`channels/${encodeURIComponent(this._lid)}/unconfirm`,{channel:this._sel});t.error&&this._say(t.error),this._load()},this._removeList=async()=>{let t=this._lid,e=this._list&&this._list.name||"The list",s=await this._post(`channels/${encodeURIComponent(t)}/remove_list`,{});s.error?this._say(s.error):(this._undo={id:t,name:e},this._view="lists",this._ask=null,this._load())},this._undoRemove=async()=>{let t=this._undo;if(!t)return;let e=await this._post(`channels/${encodeURIComponent(t.id)}/undo_remove`,{});e.error?this._say(e.error):(this._undo=null,this._say(`${t.name} is back`),this._load())}}}tF.styles=[tA,d`
      .note {
        margin: 0 0 12px;
        padding: 10px 14px;
        border-radius: 12px;
        background: rgba(77, 99, 255, 0.14);
        font-size: 14px;
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .cards {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
        gap: 12px;
      }
      .card {
        text-align: left;
        border: 0;
        border-radius: 18px;
        background: var(--card-background-color);
        color: var(--primary-text-color);
        padding: 16px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        cursor: pointer;
        font: inherit;
      }
      .card.new {
        border: 1px dashed rgba(255, 255, 255, 0.2);
        background: transparent;
      }
      .ctop {
        display: flex;
        gap: 12px;
        align-items: center;
      }
      .badge {
        font-size: 11px;
        font-weight: 700;
        padding: 6px 8px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.1);
      }
      .t1 {
        font-size: 15px;
        font-weight: 600;
      }
      .t2 {
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .form {
        padding-bottom: 12px;
      }
      .frow {
        display: flex;
        gap: 8px;
        padding: 12px 14px 0;
      }
      .chips {
        flex-wrap: wrap;
      }
      .hint2 {
        font-size: 13px;
        color: var(--secondary-text-color);
        padding: 12px 14px 0;
      }
      .chipbtn {
        border: 0;
        border-radius: 999px;
        padding: 8px 14px;
        background: rgba(255, 255, 255, 0.08);
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13px;
        cursor: pointer;
      }
      .chipbtn.on {
        background: #2f4bff;
      }
      .chipbtn[disabled] {
        opacity: 0.45;
        cursor: default;
      }
      .seg {
        display: inline-flex;
        flex-wrap: wrap;
        background: rgba(255, 255, 255, 0.07);
        border-radius: 10px;
        padding: 3px;
        gap: 2px;
      }
      .seg button {
        border: 0;
        cursor: pointer;
        font: inherit;
        font-size: 13px;
        padding: 6px 11px;
        border-radius: 8px;
        background: transparent;
        color: var(--secondary-text-color);
      }
      .seg button.on {
        background: rgba(255, 255, 255, 0.18);
        color: #fff;
        font-weight: 600;
      }
      .tools {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        align-items: center;
        margin: 16px 0 12px;
      }
      .q,
      .sidein input:not([type="checkbox"]) {
        flex: 1;
        min-width: 160px;
        box-sizing: border-box;
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 14px;
      }
      .split {
        display: grid;
        grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr);
        gap: 14px;
        align-items: start;
      }
      .tbl .row {
        cursor: pointer;
        gap: 10px;
      }
      .tbl .row.sel {
        background: rgba(77, 99, 255, 0.14);
      }
      .no {
        width: 40px;
        flex: none;
        font-variant-numeric: tabular-nums;
        color: var(--secondary-text-color);
      }
      .lg {
        width: 54px;
        height: 32px;
        border-radius: 8px;
        background: #20232c;
        flex: none;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        font-size: 10px;
      }
      .lg i {
        font-style: normal;
        font-size: 9px;
        color: var(--secondary-text-color);
        white-space: nowrap;
        overflow: hidden;
        max-width: 100%;
      }
      .lg.logo img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
      .lg.l {
        width: 120px;
        height: 72px;
        font-size: 14px;
      }
      .sidein {
        padding: 14px;
        display: flex;
        flex-direction: column;
        gap: 12px;
      }
      .shead {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        flex-wrap: wrap;
      }
      .face {
        display: flex;
        gap: 12px;
        align-items: center;
      }
      .two {
        display: grid;
        grid-template-columns: 1fr 2fr;
        gap: 10px;
      }
      label {
        display: flex;
        flex-direction: column;
        gap: 6px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      label.chk {
        flex-direction: row;
        align-items: center;
        flex-wrap: wrap;
        color: var(--primary-text-color);
      }
      .lbl {
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .acts,
      .foot {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        align-items: center;
      }
      .foot {
        margin-top: 16px;
      }
      .test {
        display: flex;
        gap: 8px;
        align-items: center;
        flex-wrap: wrap;
        border-top: 1px solid rgba(255, 255, 255, 0.06);
        padding-top: 12px;
      }
      .test .rtext {
        flex: 1;
        min-width: 160px;
      }
      .btn.red {
        background: #5a1f22;
      }
      @media (max-width: 900px) {
        .split {
          grid-template-columns: minmax(0, 1fr);
        }
      }
    `],t([tp({attribute:!1})],tF.prototype,"hass",void 0),t([tp({type:Boolean})],tF.prototype,"narrow",void 0),t([tu()],tF.prototype,"_view",void 0),t([tu()],tF.prototype,"_data",void 0),t([tu()],tF.prototype,"_list",void 0),t([tu()],tF.prototype,"_lid",void 0),t([tu()],tF.prototype,"_sel",void 0),t([tu()],tF.prototype,"_q",void 0),t([tu()],tF.prototype,"_filter",void 0),t([tu()],tF.prototype,"_svc",void 0),t([tu()],tF.prototype,"_used",void 0),t([tu()],tF.prototype,"_ask",void 0),t([tu()],tF.prototype,"_undo",void 0),t([tu()],tF.prototype,"_sent",void 0),t([tu()],tF.prototype,"_note",void 0),t([tu()],tF.prototype,"_type",void 0),tF=t([tc("proos-channels")],tF);class tK extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="App Tiles – ProOS"}async _load(){try{let t=await this.hass.fetchWithAuth("/api/proos/apps/art/list"),e=await t.json().catch(()=>({}));this._d=t.ok?e:{error:e.error||`ProOS Core answered ${t.status}`}}catch(t){this._d={error:"ProOS Core unreachable"}}}render(){if(!this.hass)return K;let t=this._d,e=(0,tP.proSectionTabs)(window.location.pathname),s=t&&t.tiles||[],i=this._q.trim().toLowerCase(),a=t=>!i||String(t.slug).toLowerCase().includes(i),o=s.filter(t=>!/^channel_/.test(t.slug)).filter(a),r=s.filter(t=>/^channel_/.test(t.slug)).filter(a),n=t&&t.connect||{},l=(t&&t.audit||{}).missing||[];return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>App Tiles</h1>
          <div class="sub">Made on ProOS Connect — this box shows what it has</div>
        </div>
      </div>
      ${e&&e.length?B`<div class="tabs">${e.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${!t?B`<div class="list"><div class="empty">Reading the tiles…</div></div>`:t.error?B`<div class="list"><div class="empty">Couldn't read the tiles — ${t.error}</div></div>`:B`<div class="list">
                <div class="row">
                  <span class="rtext"
                    ><span class="rname">${n.live?"From ProOS Connect":"Not mirroring yet"}</span
                    ><span class="rline"
                      >${n.live?`${n.tiles||0} ${1===(n.tiles||0)?"tile":"tiles"} in the library`:""}${(n.failed||[]).length?` \xb7 ${n.failed.length} still to arrive`:""}${l.length?` \xb7 ${l.length} ${1===l.length?"app here still shows":"apps here still show"} a wordmark — ProOS Connect has been told: ${l.map(t=>t.name||t.slug).join(", ")}`:""}</span
                    ></span
                  >
                  <span class="chip ${n.live?"green":"amber"}">${n.live?"Live":"Waiting"}</span>
                </div>
              </div>
              <div class="tools"><input class="q" placeholder="Filter tiles…" .value=${this._q} @input=${t=>this._q=t.target.value} /></div>
              <div class="head">Apps · ${o.length}</div>
              <div class="grid">${o.map(t=>this._card(t))}</div>
              ${r.length?B`<div class="head">Channels · ${r.length}</div><div class="grid">${r.map(t=>this._card(t))}</div>`:K}`}
    </div>`}_card(t){return B`<div class="tile ${"hidden"===t.origin?"hid":""}">
      <div class="art"><img loading="lazy" alt="" src=${`/api/proos/apps/art/tile/${encodeURIComponent(t.slug)}.png`} /></div>
      <div class="nm">${t.slug}</div>
    </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._d=null,this._q="",this._first=!1}}tK.styles=[tA,d`
      .tools {
        margin: 16px 0 4px;
      }
      .q {
        width: 100%;
        box-sizing: border-box;
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 14px;
      }
      .grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
        gap: 10px;
      }
      .tile {
        border-radius: 14px;
        overflow: hidden;
        background: var(--card-background-color);
      }
      .tile.hid {
        opacity: 0.45;
      }
      .art {
        aspect-ratio: 5 / 3;
        background: #0c0d10;
      }
      .art img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
      }
      .nm {
        padding: 8px 10px;
        font-size: 12px;
        font-family: ui-monospace, Menlo, monospace;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    `],t([tp({attribute:!1})],tK.prototype,"hass",void 0),t([tp({type:Boolean})],tK.prototype,"narrow",void 0),t([tu()],tK.prototype,"_d",void 0),t([tu()],tK.prototype,"_q",void 0),tK=t([tc("proos-tiles")],tK),window.__proosKit["components/ha-dialog"],window.__proosKit["components/ha-dialog-footer"],window.__proosKit["components/ha-button"],window.__proosKit["components/ha-spinner"];let tZ=new Set(["samsungtv_smart","samsungtv","apple_tv","androidtv_remote","androidtv","cast","sonos","heos","denonavr","yamaha_musiccast","webostv","braviatv","roku","onkyo","bluesound"]),tG="proos-av-land";class tJ extends tl{willUpdate(){this.hass&&this.areaId&&!this._asked&&(this._asked=!0,this._load())}connectedCallback(){super.connectedCallback(),this._landTimer=window.setInterval(()=>this._land(),5e3)}disconnectedCallback(){super.disconnectedCallback(),this._landTimer&&clearInterval(this._landTimer)}async _core(t,e){let s=await this.hass.fetchWithAuth(`/api/proos/${t}`,{method:void 0===e?"GET":"POST",headers:{"Content-Type":"application/json"},body:void 0===e?void 0:JSON.stringify(e)}),i={};try{i=await s.json()}catch(t){i={}}if(!s.ok)throw Error(i.error||(502===s.status?"ProOS Core is not answering":`ProOS answered ${s.status}`));return i}async _load(){this._err="";try{let[t,e,s]=await Promise.all([this._core("project/preview",{}),this._core("project/unassigned").catch(()=>({devices:[]})),this._core("catalog").catch(()=>({integrations:{}}))]);this._proj=t;let i=(t.areas||{})[this.areaId];this._rec=i?JSON.parse(JSON.stringify(i)):{area_id:this.areaId,none:!0},this._unassigned=e.devices||[];let a={};Object.entries(s&&s.integrations||{}).forEach(([t,e])=>{a[t]=String(e&&e.tier||"")}),this._tiers=a,this._dirty=!1}catch(t){this._err=t.message||String(t)}this._loadActs(),this._loadRoomDevs(),this._loadFlows(),this._land()}async _loadActs(){try{let t=await this._core(`project/activities?area=${encodeURIComponent(this.areaId)}`);this._acts=t.activities||[]}catch(t){this._acts=[]}}async _loadRoomDevs(){try{let t=await this._core(`areas/${encodeURIComponent(this.areaId)}/devices`);this._roomDevs=t.devices||[]}catch(t){this._roomDevs=[]}}async _loadFlows(){try{let t=await this.hass.callWS({type:"config_entries/flow/progress"});this._flows=(t||[]).filter(t=>tZ.has(t.handler))}catch(t){this._flows=[]}}async _land(){let t;try{t=JSON.parse(sessionStorage.getItem(tG)||"null")}catch(e){t=null}if(!t||t.area!==this.areaId)return;if(Date.now()-(t.at||0)>27e5)return void sessionStorage.removeItem(tG);let e=[];try{e=(await this._core("project/unassigned")).devices||[]}catch(t){return}let s=new Set(t.before||[]),i=e.filter(t=>t.entity&&!s.has(t.entity));if(i.length){for(let t of i)try{await this._core("project/assign",{entity_id:t.entity,area_id:this.areaId})}catch(t){}t.before=[...s,...i.map(t=>t.entity)],sessionStorage.setItem(tG,JSON.stringify(t)),this._note=`${i.map(t=>t.name||t.entity).join(", ")} added to ${this.roomName}`,this._load()}}_addIntegration(){sessionStorage.setItem(tG,JSON.stringify({area:this.areaId,at:Date.now(),before:this._unassigned.map(t=>t.entity),back:location.pathname+location.search})),(0,tk.navigate)(`/config/integrations/dashboard/add?room=${encodeURIComponent(this.areaId)}`)}_live(t){return!!(t&&this.hass.states[t])}_members(){let t=this._rec||{},e=new Set([t.display,...t.sources||[],...t.audio||[],...t.speakers||[],t.avswitch?.entity].filter(t=>this._live(t))),s=Array.isArray(t.order)?t.order.filter(t=>e.has(t)):[],i=[...e].filter(t=>!s.includes(t)),a=e=>e===t.display?0:(t.sources||[]).includes(e)?1:2;return i.sort((t,e)=>a(t)-a(e)),[...s,...i]}_candidates(){let t=(this._rec||{}).candidates||{},e=new Set(this._members());return[t.display,...t.sources||[],...t.audio||[]].filter(t=>this._live(t)).filter((t,s,i)=>i.indexOf(t)===s&&!e.has(t))}_has(t,e){let s=this._rec||{};return"display"===e?s.display===t:"source"===e?(s.sources||[]).includes(t):"tvaudio"===e?s.tvaudio===t:"speaker"===e?(s.audio||[]).includes(t)&&s.tvaudio!==t:s.avswitch?.entity===t}_group(t){let e=this._rec||{},s=e.candidates||{};return s.display===t||e.display===t||e.meta?.[t]?.display_ok?"display":(s.sources||[]).includes(t)||(e.sources||[]).includes(t)?"source":"audio"}_offered(t){let e=this._group(t),s=(this.hass.states[t]?.attributes?.source_list||[]).length;if("display"===e)return["display","source"];if("source"===e)return["source"];let i=["tvaudio","speaker"];return s>1&&i.push("avswitch"),i}_touch(){this._rec={...this._rec},this._dirty=!0,this._note=""}_toggle(t,e){let s=this._rec;s.sources=s.sources||[],s.audio=s.audio||[],s.speakers=s.speakers||[],s.inputs=s.inputs||{};let i=this._has(t,e);"display"===e?s.display=i?null:t:"source"===e?s.sources=i?s.sources.filter(e=>e!==t):[...s.sources,t]:"tvaudio"===e?i?s.tvaudio=null:(s.tvaudio=t,s.audio.includes(t)||(s.audio=[...s.audio,t])):"speaker"===e?i||s.tvaudio===t?(s.audio=s.audio.filter(e=>e!==t),s.tvaudio===t&&(s.tvaudio=null)):s.audio=[...s.audio,t]:s.avswitch=i?null:{entity:t,inputs:{},output:"",broadcast:""},s.speakers=[...s.audio],Array.isArray(s.order)||(s.order=[]),s.order.includes(t)||(s.order=[...s.order,t]),this._touch()}_remove(t){let e=this._rec;e.display===t&&(e.display=null),e.sources=(e.sources||[]).filter(e=>e!==t),e.audio=(e.audio||[]).filter(e=>e!==t),e.speakers=[...e.audio],e.tvaudio===t&&(e.tvaudio=null),e.avswitch?.entity===t&&(e.avswitch=null),e.inputs&&delete e.inputs[t],this._touch()}_addCandidate(t){let e=this._group(t);this._toggle(t,"display"===e?this._rec.display?"source":"display":"source"===e?"source":"speaker")}async _assign(t){this._busy=!0;try{await this._core("project/assign",{entity_id:t,area_id:this.areaId}),await this._load(),this._addCandidate(t)}catch(t){this._err=t.message||String(t)}this._busy=!1}_displayInputs(){let t=this._rec||{},e=t.display,s=e&&this.hass.states[e]?.attributes?.source_list||[];if(Array.isArray(s)&&s.length)return s;let i=e&&t.meta?.[e]?.discrete_inputs||[],a=(Array.isArray(i)?i:[]).map(t=>"string"==typeof t?t:t?.name).filter(Boolean);return a.length?a:["HDMI 1","HDMI 2","HDMI 3","HDMI 4"]}_tunerGuess(){let t=["tv","live tv","digital tv","dtv","antenna","aerial","tuner","freeview","air","digitaltv"];return this._displayInputs().find(e=>t.includes(String(e).trim().toLowerCase()))||""}_switchInputs(){let t=this._rec?.avswitch?.entity,e=t&&this.hass.states[t]?.attributes?.source_list||[];return Array.isArray(e)?e:[]}_setInput(t,e){this._rec.inputs={...this._rec.inputs||{},[t]:e},this._touch()}_setSwitch(t,e){this._rec.avswitch={...this._rec.avswitch,[t]:e},this._touch()}_setSwitchInput(t,e){let s=this._rec.avswitch;s.inputs={...s.inputs||{},[t]:e},this._touch()}_blocker(){let t=this._rec||{},e=(t.sources||[]).filter(t=>this._live(t));if(e.length&&!t.display)return"This room has sources but no display. Give one device the Display role.";let s=t.avswitch?.entity,i=e.filter(e=>e!==t.display&&e!==s&&(s?!(t.avswitch.inputs||{})[e]:!(t.inputs||{})[e]));return i.length?`Pick the input ${this._name(i[0])} uses${s?" on the receiver":" on the display"}.`:""}async _save(){let t=this._blocker();if(t){this._err=t;return}this._busy=!0,this._err="",this._note="Saving and building the activities…";try{let t=await this._core("project"),e={...t.areas||{}},s={...this._rec};delete s.none,delete s.slots,delete s.withheld,s.order=this._members(),s.committed=!!(s.display||(s.sources||[]).length||(s.audio||[]).length),e[this.areaId]=s;let i=await this._core("project",{...t,areas:e});if(i.error)throw Error(i.error);let a=(i.activities&&i.activities.rooms||[]).find(t=>t.area===this.areaId)||{},o=(a.created||[]).length,r=o+(a.refreshed||[]).length+(a.kept||[]).length;try{await this._core("dashboard/publish",{})}catch(t){}await this._load(),this._note=r?`Room saved \xb7 ${r} ${1===r?"activity":"activities"} ready${o?` (${o} new)`:""} \xb7 dashboards told`:"Room saved · dashboards told"}catch(t){this._err=t.message||String(t),this._note=""}this._busy=!1}async _publish(){this._busy=!0;try{await this._core("dashboard/publish",{}),this._note="Dashboards told to update"}catch(t){this._err=t.message||String(t)}this._busy=!1}_short(t){return String(t.alias||t.label||t.object_id).replace(/^ProOS\s*·\s*[^·]+·\s*/,"").trim()}async _fire(t){this._note=`Running ${this._short(t)}…`;let e=null;try{let s=await this._core(`rooms/${encodeURIComponent(this.areaId)}/fire_plan?script=${encodeURIComponent(t.entity_id)}`);Array.isArray(s.steps)&&s.steps.length&&(e=s.steps)}catch(t){e=null}for(let s of(e||(e=this._acts.filter(e=>e.entity_id&&e.entity_id!==t.entity_id).map(t=>({domain:"script",service:"turn_off",entity_id:t.entity_id}))).push({domain:"script",service:"turn_on",entity_id:t.entity_id}),e))try{await this.hass.callService(s.domain,s.service,s.data||{},{entity_id:s.entity_id})}catch(t){}this._note=`${this._short(t)} sent`}_editAct(t){(0,tk.navigate)(`/config/script/edit/${encodeURIComponent(t.object_id)}`)}async _resetAct(t){if(!t.edited||confirm(`Reset “${this._short(t)}”? Your edits are overwritten.`))try{let e=await this._core("project/activities/regenerate",{area:this.areaId,object_id:t.object_id});if(!e||!1===e.ok)throw Error(e&&e.error||"Reset failed");this._note=`${this._short(t)} rebuilt from the room`,this._loadActs()}catch(t){this._err=t.message||String(t)}}async _roomDevSave(t,e,s){try{let i=await this._core(`areas/${encodeURIComponent(this.areaId)}/devices`,{updates:[{entity_id:t,[e]:s}]});this._roomDevs=i.devices||this._roomDevs}catch(t){this._err=t.message||String(t)}}_dragStart(t,e){t.preventDefault(),t.target.setPointerCapture?.(t.pointerId),this._drag={e,y:t.clientY,over:this._members().indexOf(e)}}_dragMove(t){if(!this._drag)return;let e=[...this.renderRoot.querySelectorAll(".dev")],s=e.length-1;for(let i=0;i<e.length;i++){let a=e[i].getBoundingClientRect();if(t.clientY<a.top+a.height/2){s=i;break}}s!==this._drag.over&&(this._drag={...this._drag,over:s})}_dragEnd(){if(!this._drag)return;let t=this._members(),e=t.indexOf(this._drag.e),s=this._drag.over;this._drag=void 0,e<0||e===s||(t.splice(s,0,t.splice(e,1)[0]),this._rec.order=t,this._touch())}_name(t){let e=this.hass.entities[t],s=e?.device_id?this.hass.devices[e.device_id]:void 0;return s?.name_by_user||s?.name||this.hass.states[t]?.attributes?.friendly_name||t}_integration(t){return this._rec?.meta?.[t]?.integration||this.hass.entities[t]?.platform||""}_intName(t){return this.hass.localize(`component.${t}.title`)||t.replace(/_/g," ").replace(/\b\w/g,t=>t.toUpperCase())}_tier(t){return"certified"===this._tiers[t]?B`<span class="cert">CERTIFIED</span>`:B`<span class="unc">Not certified</span>`}_sel(t,e,s,i){return B`<label class="sel"
      ><span>${t}</span
      ><select @change=${t=>i(t.target.value)}>
        <option value="" ?selected=${!s}>— choose —</option>
        ${e.map(t=>B`<option .value=${t} ?selected=${s===t}>${t}</option>`)}
      </select></label
    >`}_devRow(t,e){let s=this._rec,i=this._integration(t),a=s.avswitch?.entity,o=this._has(t,"source"),r=[];if(o&&t===s.display){let e=(s.inputs||{})[t]||this._tunerGuess();r.push(B`<div class="note">▣ Also a source — Watch TV is the TV's own live TV tuner</div>`),r.push(this._sel("Live TV (the TV's tuner)",this._displayInputs(),e||"",e=>this._setInput(t,e)))}else o&&t!==a&&r.push(a?this._sel("Receiver input",this._switchInputs(),(s.avswitch.inputs||{})[t]||"",e=>this._setSwitchInput(t,e)):this._sel("Display input",this._displayInputs(),(s.inputs||{})[t]||"",e=>this._setInput(t,e)));t===a&&(r.push(B`<div class="note">⇄ AV switch — sources go through it and its output feeds the display</div>`),r.push(this._sel("Output → display input",this._displayInputs(),s.avswitch.output||"",t=>this._setSwitch("output",t))),r.push(this._sel("TV audio input",this._switchInputs(),s.avswitch.broadcast||"",t=>this._setSwitch("broadcast",t)))),s.tvaudio===t&&r.push(B`<div class="note">♪ Plays the TV's sound${this._has(t,"speaker")||(s.audio||[]).includes(t)?" and the room's music":""}</div>`);let n=this._drag&&this._drag.e===t,l=this._drag&&!n&&this._drag.over===e;return B`<div class="dev ${n?"dragging":""} ${l?"gap":""}">
      <div class="dtop">
        <span
          class="grip"
          title="Drag to order"
          aria-label="Drag to order"
          @pointerdown=${e=>this._dragStart(e,t)}
          >⠿</span
        >
        <span class="dn">${this._name(t)}</span>
        <span class="info">${i?this._intName(i):""} ${i?this._tier(i):K}</span>
      </div>
      <div class="rchips">
        ${this._offered(t).filter(e=>"avswitch"!==e||!a||a===t).map(e=>B`<button class="c ${this._has(t,e)?"on":""}" @click=${()=>this._toggle(t,e)}>
                ${tJ._ROLE[e]}
              </button>`)}
        <button class="lk rm" @click=${()=>this._remove(t)}>Remove</button>
      </div>
      ${r}
    </div>`}render(){if(!this.hass)return K;let t=this._rec,e=t&&!t.none?this._members():[],s=t&&!t.none?this._candidates():[],i=t&&!t.none?this._blocker():"",a=this._roomDevs.filter(t=>!t.av_part),o=new Set([...e,...s]),r=this._unassigned.filter(t=>t.entity&&!o.has(t.entity)),n=[];Object.values(this._proj&&this._proj.areas||{}).forEach(t=>{if(!t||t.area_id===this.areaId||!t.committed)return;let e=new Set([t.display,...t.sources||[],...t.audio||[]]),s=t.candidates||{};[s.display,...s.sources||[],...s.audio||[]].forEach(s=>{s&&this._live(s)&&!e.has(s)&&!o.has(s)&&!n.some(t=>t.e===s)&&n.push({e:s,room:t.name||"another room"})})});let l=t?.display,d=l&&Object.values(this.hass.entities).some(t=>t.device_id&&t.device_id===this.hass.entities[l]?.device_id&&t.entity_id.startsWith("switch.")&&/art_mode/.test(t.entity_id)),c=t?.tvaudio&&t.tvaudio!==t.display?"Through the room speaker · one media card":"The TV keeps its own sound";return B`<div
      class="page"
      @pointermove=${this._dragMove}
      @pointerup=${this._dragEnd}
      @pointercancel=${this._dragEnd}
    >
      <div class="top">
        <button class="pill" @click=${()=>this.dispatchEvent(new CustomEvent("close"))}>‹ ${this.roomName||"Room"}</button>
      </div>
      <div class="titlerow">
        <h1>AV Setup</h1>
        <span class="sub">${e.length} AV ${1===e.length?"device":"devices"}${t?.committed?" · saved":""}${this._dirty?" · not saved yet":""}</span>
      </div>
      ${this._err?B`<div class="err">${this._err}</div>`:K}
      ${this._note?B`<div class="ok">${this._note}</div>`:K}
      ${!t?B`<div class="empty">Asking ProOS…</div>`:B`<div class="grid">
            <div class="card">
              <div class="ct">Devices &amp; AV</div>
              <div class="lbl">AV — GIVE EACH ONE A ROLE · DRAG ⠿ TO ORDER</div>
              ${e.length?e.map((t,e)=>this._devRow(t,e)):B`<div class="empty">No AV equipment set up yet. Add it from the list on the right.</div>`}
              ${l?B`<div class="lbl">TV AUDIO</div>
                    <div class="line">${c}</div>`:K}
              ${d?B`<div class="lbl">WHAT "OFF" MEANS IN THIS ROOM</div>
                    ${this._sel("The TV goes to",["Full off — screen off","Art Mode — rests on artwork"],"art"===t.off_state?"Art Mode — rests on artwork":"Full off — screen off",t=>{this._rec.off_state=t.startsWith("Art")?"art":"full",this._touch()})}`:K}
              <div class="lbl">
                EVERYTHING ELSE — WHAT ASSIST CAN USE
                <button class="lk" style="float:right" @click=${this._loadRoomDevs}>Re-scan</button>
              </div>
              ${a.length?a.map(t=>B`<div class="odev ${t.excluded?"off":""}">
                      <span class="on">${t.name}<span class="info">${t.domain}${t.offline?" · offline":null!=t.state?` \xb7 ${t.state}`:""}</span></span>
                      ${!t.excluded&&["light","switch","fan"].includes(t.domain)?B`<button class="t ${t.power_exclude?"":"on"}" @click=${()=>this._roomDevSave(t.entity_id,"power_exclude",!t.power_exclude)}>Room Off/On</button>`:K}
                      ${!t.excluded?B`<button class="t ${t.awareness_exclude?"":"on"}" @click=${()=>this._roomDevSave(t.entity_id,"awareness_exclude",!t.awareness_exclude)}>Watched</button>`:K}
                      <button class="t ${t.excluded?"":"on"}" @click=${()=>this._roomDevSave(t.entity_id,"excluded",!t.excluded)}>${t.excluded?"Hidden from Assist":"Assist"}</button>
                    </div>`):B`<div class="empty">Nothing else in this room.</div>`}
            </div>
            <div class="side">
              <div class="card">
                <div class="ct">Add to this room</div>
                <button class="addbig" @click=${this._addIntegration}>＋ Add a device or integration</button>
                ${s.length?B`<div class="lbl">IN THIS ROOM — NOT ADDED</div>
                      ${s.map(t=>B`<div class="arow">
                          <span>${this._name(t)} <span class="info">· ${this._intName(this._integration(t))}</span></span
                          ><button class="lk" @click=${()=>this._addCandidate(t)}>Add ›</button>
                        </div>`)}`:K}
                ${r.length||n.length?B`<div class="lbl">AVAILABLE</div>
                      ${r.map(t=>B`<div class="arow">
                          <span>${t.name||t.entity} <span class="info">· ${this._intName(t.integration||"")} · no room</span></span
                          ><button class="lk" ?disabled=${this._busy} @click=${()=>this._assign(t.entity)}>Add ›</button>
                        </div>`)}
                      ${n.map(t=>B`<div class="arow">
                          <span>${this._name(t.e)} <span class="info">· in ${t.room}, not used there</span></span
                          ><button class="lk" ?disabled=${this._busy} @click=${()=>this._assign(t.e)}>Add ›</button>
                        </div>`)}`:K}
                ${this._flows.length?B`<div class="lbl">DISCOVERED</div>
                      ${this._flows.slice(0,5).map(t=>B`<div class="arow">
                          <span>${t.context&&t.context.title_placeholders&&t.context.title_placeholders.name||this._intName(t.handler)} <span class="info">· ${this._intName(t.handler)}</span></span
                          ><button class="lk" @click=${this._addIntegration}>Set up ›</button>
                        </div>`)}
                      ${this._flows.length>5?B`<button class="lk" style="align-self:flex-start" @click=${this._addIntegration}>${this._flows.length-5} more found on the network ›</button>`:K}`:K}
              </div>
              <div class="card">
                ${i?B`<div class="warn">${i}</div>`:K}
                <button class="big pri" ?disabled=${this._busy||!!i||t.none} @click=${this._save}>
                  ${this._busy?"Working…":"Save Room — builds the activities"}
                </button>
                ${t.committed?B`<button class="big" @click=${()=>this.dispatchEvent(new CustomEvent("test-room"))}>▶ Test the Room</button>
                      <div class="two">
                        <button class="big quiet" ?disabled=${this._busy} @click=${this._publish}>⟳ Update dashboards</button>
                        <button class="big quiet" @click=${()=>this._recOpen=!this._recOpen}>⚙ Device recovery</button>
                      </div>
                      ${this._recOpen?B`<div class="info">How ProOS brings each device back when it stops answering is set on the device's own page:</div>
                            ${e.map(t=>{let e=this.hass.entities[t]?.device_id;return e?B`<div class="arow"><span>${this._name(t)}</span><button class="lk" @click=${()=>(0,tk.navigate)(`/config/devices/device/${e}`)}>Open ›</button></div>`:K})}`:K}`:K}
              </div>
              ${t.committed||this._acts.length?B`<div class="card">
                    <div class="ct">Activities</div>
                    ${this._acts.length?B`<div class="acts">
                            ${this._acts.map(t=>B`<button
                                class="act ${this._actOpen===t.object_id?"open":""}"
                                @click=${()=>this._actOpen=this._actOpen===t.object_id?"":t.object_id}
                              >
                                <span class=${t.edited?"ed":"gen"}>${t.edited?"edited":"generated"}</span>
                                ${this._short(t)}
                              </button>`)}
                          </div>
                          ${this._acts.filter(t=>t.object_id===this._actOpen).map(t=>B`<div class="asheet">
                                <div class="ah"><b>${this._short(t)}</b><span class=${t.edited?"ed":"gen"}>${t.edited?"Edited by you":"Built by ProOS"}</span></div>
                                <button class="big pri" @click=${()=>this._fire(t)}>▶ Test-fire</button>
                                <div class="two">
                                  <button class="big quiet" @click=${()=>this._editAct(t)}>✎ Edit</button>
                                  <button class="big quiet amber" @click=${()=>this._resetAct(t)}>↺ Reset to generated</button>
                                </div>
                              </div>`)}
                          ${this._actOpen&&this._note?B`<div class="info">${this._note}</div>`:K}
                          <div class="info">Tap one to Test-fire, Edit or Reset. They're the platform's own scripts.</div>`:B`<div class="empty">No activities built yet — Save Room builds them.</div>`}
                  </div>`:K}
            </div>
          </div>`}
    </div>`}constructor(...t){super(...t),this.areaId="",this.roomName="",this._err="",this._note="",this._busy=!1,this._dirty=!1,this._acts=[],this._actOpen="",this._unassigned=[],this._flows=[],this._roomDevs=[],this._tiers={},this._recOpen=!1,this._asked=!1}}tJ._ROLE={display:"Display",source:"Source",tvaudio:"TV-audio",speaker:"Speaker",avswitch:"AV switch"},tJ.styles=[tA,d`
      .titlerow h1 {
        margin: 0;
      }
      .grid {
        display: grid;
        grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr);
        gap: 16px;
        align-items: start;
      }
      @media (max-width: 900px) {
        .grid {
          grid-template-columns: minmax(0, 1fr);
        }
      }
      .side {
        display: flex;
        flex-direction: column;
        gap: 16px;
        min-width: 0;
      }
      .card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 22px;
        padding: 18px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        min-width: 0;
      }
      .ct {
        font-size: 16px;
        font-weight: 600;
      }
      .lbl {
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.07em;
        color: var(--secondary-text-color);
        margin-top: 6px;
      }
      .dev {
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.07);
        padding: 12px 14px;
        display: flex;
        flex-direction: column;
        gap: 9px;
      }
      .dev.dragging {
        opacity: 0.55;
      }
      .dev.gap {
        box-shadow: 0 -3px 0 var(--primary-color);
      }
      .dtop {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
      }
      .grip {
        cursor: grab;
        touch-action: none;
        color: var(--secondary-text-color);
        padding: 4px 6px;
        user-select: none;
      }
      .dn {
        font-size: 15px;
        font-weight: 600;
        flex: 1;
        min-width: 0;
      }
      .info {
        font-size: 12px;
        color: var(--secondary-text-color);
        font-weight: 400;
      }
      .cert {
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 0.05em;
        color: #fff;
        background: var(--primary-color);
        border-radius: 5px;
        padding: 1px 6px;
        margin-left: 6px;
      }
      .unc {
        font-size: 11px;
        margin-left: 6px;
      }
      .rchips {
        display: flex;
        gap: 6px;
        flex-wrap: wrap;
        align-items: center;
      }
      .c {
        font: inherit;
        font-size: 13px;
        padding: 6px 12px;
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.16);
        background: transparent;
        color: var(--primary-text-color);
        cursor: pointer;
        min-height: 32px;
      }
      .c.on {
        background: var(--primary-color);
        border-color: var(--primary-color);
        color: #fff;
      }
      .lk {
        font: inherit;
        font-size: 13px;
        background: none;
        border: 0;
        color: var(--primary-color);
        cursor: pointer;
        padding: 4px;
      }
      .rm {
        margin-left: auto;
        color: var(--secondary-text-color);
      }
      .sel {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .sel select {
        flex: 1;
        font: inherit;
        font-size: 13px;
        padding: 7px 10px;
        border-radius: 9px;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.12);
        color: var(--primary-text-color);
      }
      .note,
      .line {
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .odev {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
        padding: 9px 12px;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.03);
      }
      .odev.off .on {
        opacity: 0.55;
      }
      .odev .on {
        flex: 1;
        min-width: 140px;
        font-size: 14px;
        display: flex;
        flex-direction: column;
      }
      .t {
        font: inherit;
        font-size: 12px;
        padding: 4px 10px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.14);
        background: transparent;
        color: var(--secondary-text-color);
        cursor: pointer;
      }
      .t.on {
        color: var(--primary-text-color);
        border-color: var(--primary-color);
      }
      .addbig {
        font: inherit;
        font-size: 14px;
        font-weight: 600;
        text-align: left;
        padding: 13px 14px;
        border-radius: 12px;
        background: rgba(77, 99, 255, 0.14);
        border: 1px dashed rgba(77, 99, 255, 0.6);
        color: var(--primary-text-color);
        cursor: pointer;
      }
      .arow {
        display: flex;
        align-items: center;
        gap: 10px;
        justify-content: space-between;
        padding: 8px 12px;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.03);
        font-size: 14px;
      }
      .big {
        font: inherit;
        font-size: 14px;
        font-weight: 600;
        padding: 12px;
        border-radius: 12px;
        border: 0;
        width: 100%;
        cursor: pointer;
        background: rgba(255, 255, 255, 0.08);
        color: var(--primary-text-color);
      }
      .big.pri {
        background: var(--primary-color);
        color: #fff;
      }
      .big.quiet {
        background: rgba(255, 255, 255, 0.05);
        font-weight: 500;
        font-size: 13px;
      }
      .big.amber {
        color: #f1c27a;
      }
      .big[disabled] {
        opacity: 0.45;
        cursor: default;
      }
      .two {
        display: flex;
        gap: 8px;
      }
      .acts {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
      }
      .act {
        font: inherit;
        font-size: 13px;
        padding: 7px 12px;
        border-radius: 16px;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: var(--primary-text-color);
        cursor: pointer;
      }
      .act.open {
        border-color: var(--primary-color);
      }
      .gen {
        font-size: 10px;
        color: #86dcb3;
        margin-right: 5px;
      }
      .ed {
        font-size: 10px;
        color: #f1c27a;
        margin-right: 5px;
      }
      .asheet {
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 14px;
        display: flex;
        flex-direction: column;
        gap: 8px;
      }
      .ah {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }
      .warn,
      .err {
        font-size: 13px;
        color: #f1c27a;
        background: rgba(224, 164, 58, 0.12);
        border: 1px solid rgba(224, 164, 58, 0.4);
        border-radius: 12px;
        padding: 10px 12px;
      }
      .ok {
        font-size: 13px;
        background: rgba(76, 175, 130, 0.12);
        border: 1px solid rgba(76, 175, 130, 0.4);
        border-radius: 12px;
        padding: 10px 12px;
        margin-bottom: 12px;
      }
      .err {
        margin-bottom: 12px;
      }
    `],t([tp({attribute:!1})],tJ.prototype,"hass",void 0),t([tp()],tJ.prototype,"areaId",void 0),t([tp()],tJ.prototype,"roomName",void 0),t([tu()],tJ.prototype,"_proj",void 0),t([tu()],tJ.prototype,"_rec",void 0),t([tu()],tJ.prototype,"_err",void 0),t([tu()],tJ.prototype,"_note",void 0),t([tu()],tJ.prototype,"_busy",void 0),t([tu()],tJ.prototype,"_dirty",void 0),t([tu()],tJ.prototype,"_acts",void 0),t([tu()],tJ.prototype,"_actOpen",void 0),t([tu()],tJ.prototype,"_unassigned",void 0),t([tu()],tJ.prototype,"_flows",void 0),t([tu()],tJ.prototype,"_roomDevs",void 0),t([tu()],tJ.prototype,"_tiers",void 0),t([tu()],tJ.prototype,"_recOpen",void 0),t([tu()],tJ.prototype,"_drag",void 0),tJ=t([tc("proos-av-setup")],tJ);let tQ=window.__proosKit["common/dom/fire_event"];class tY extends tl{willUpdate(){this.hass&&this.areaId&&!this._first&&(this._first=!0,this._load())}updated(){document.title="Room Options – ProOS"}async _call(t,e){try{let s=await this.hass.fetchWithAuth(`/api/proos/rooms/${encodeURIComponent(this.areaId)}/${t}`,void 0===e?{cache:"no-store"}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(e)});return[s.status,await s.json().catch(()=>({}))]}catch(t){return[0,null]}}async _load(){let[t,e]=await this._call("assist-voice");this._v=200===t?e:{err:!0}}async _setReplies(t){let[e]=await this._call("assist-voice",{enabled:t});this._msg=200===e?t?"Spoken replies on":"Spoken replies off":"Only installer accounts can change this",this._load()}async _setVol(t){let[e,s]=await this._call("voice-volume",{volume:"own"===t?"own":parseInt(t,10)});this._msg=403===e?"Only installer accounts can change this":200!==e?s&&s.error||"Could not save":"Voice volume saved",this._load()}async _testVol(){this._msg="Speaking…";let[t,e]=await this._call("voice-volume",{test:!0}),s=e&&e.spoke||{};this._msg=t?s.sent?`Speaking now${s.volume?` at ${s.volume}%`:""}`:`Couldn’t speak: ${s.why||e&&e.error||"unknown"}`:"Could not reach ProOS Core"}async _setMic(t,e){let[s,i]=await this._call("mic-replies",{entity:t,replies:e});403===s?this._msg="Only installer accounts can change this":200!==s&&(this._msg=i&&i.error||"Could not save"),this._load()}render(){if(!this.hass)return K;let t=this.hass.areas[this.areaId],e=t?.name||"Room",s=this._v;return B`<div class="page">
      <div class="top">
        <a class="pill" href="#" @click=${t=>{t.preventDefault(),history.back()}}>‹ ${e}</a>
      </div>
      <div class="titlerow"><div><h1>Room Options</h1><div class="sub">${e}</div></div></div>
      ${this._msg?B`<div class="msg">${this._msg}</div>`:K}
      <div class="cols">
        <div class="card">
          <div class="t">Identity</div>
          <div class="idrow">
            <div class="ph" style=${t?.picture?`background-image:url('${t.picture}')`:""}></div>
            <div>
              <div class="nm">${e}</div>
              <button class="btn quiet small" @click=${()=>(0,tQ.fireEvent)(this,"edit-room")}>Change Name and Picture</button>
            </div>
          </div>
        </div>
        <div class="card">
          <div class="t">Assist Voice Replies</div>
          ${!s?B`<div class="s">Loading…</div>`:s.err?B`<div class="s">Unavailable.</div>`:B`<div class="s">
                    Assist used from this room’s page speaks its reply through the room’s speaker.${s.speaker?"":" · no committed speaker in this room"}${s.engine?"":" · no speech engine on the box"}
                  </div>
                  <div class="row">
                    <span class="nm2">Speak Replies</span>
                    <button class="sw ${s.enabled?"on":""}" role="switch" aria-checked=${!!s.enabled} @click=${()=>this._setReplies(!s.enabled)}><span></span></button>
                  </div>
                  <div class="row">
                    <span class="nm2"
                      >Voice Volume
                      <span class="s blk"
                        >${s.voice_volume_ok?"announce"===s.voice_volume_how?"How loud spoken replies are in this room. The music stays at its own volume.":"How loud spoken replies are in this room. This speaker can’t play a reply over music, so ProOS sets its volume for the reply and puts it back after.":!s.committed||!s.voice_endpoint?"Commission this room with an audio endpoint to set how loud replies are.":"This room’s speaker can’t set a volume — it speaks at its own level."}</span
                      ></span
                    >
                    ${s.voice_volume_ok?B`<select @change=${t=>this._setVol(t.target.value)}>
                            ${["own","10","15","20","25","30","35","40","45","50","60","70","80","90","100"].map(t=>{let e="own"===t?null==s.voice_volume:String(s.voice_volume)===t;return B`<option value=${t} ?selected=${e}>
                                ${"own"===t?"Speaker’s Own":`${t}%${Number(t)===s.voice_volume_default?" (Default)":""}`}
                              </option>`})}
                          </select>
                          <button class="btn quiet small" @click=${this._testVol}>Test</button>`:K}
                  </div>
                  ${(s.voice_endpoint&&s.mics||[]).map(t=>{let e=t.name||this.hass.states[t.entity]?.attributes.friendly_name||String(t.entity).split(".").pop().replace(/_/g," ");return B`<div class="row">
                      <span class="nm2">${e.replace(/Home Assistant/g,"ProOS")}<span class="s blk">Replies Through</span></span>
                      <span class="seg">
                        ${[["room","Room Speakers"],["device","This Device"]].map(([e,s])=>B`<button class=${t.replies===e?"on":""} @click=${()=>this._setMic(t.entity,e)}>${s}</button>`)}
                      </span>
                    </div>`})}`}
        </div>
      </div>
    </div>`}constructor(...t){super(...t),this.areaId="",this._v=null,this._msg="",this._first=!1}}tY.styles=[tA,d`
      .cols {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        align-items: start;
      }
      @media (max-width: 800px) {
        .cols {
          grid-template-columns: 1fr;
        }
      }
      .card {
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .t {
        font-size: 15px;
        font-weight: 600;
      }
      .s {
        margin-top: 4px;
        font-size: 12px;
        line-height: 1.5;
        color: var(--secondary-text-color);
      }
      .s.blk {
        display: block;
        font-weight: 400;
      }
      .idrow {
        display: flex;
        gap: 14px;
        margin-top: 12px;
        align-items: center;
        flex-wrap: wrap;
      }
      .ph {
        width: 150px;
        height: 96px;
        border-radius: 14px;
        flex: none;
        background: #1b1d23 center / cover no-repeat;
      }
      .nm {
        font-size: 16px;
        font-weight: 600;
        margin-bottom: 8px;
      }
      .row {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 12px 0 0;
        margin-top: 12px;
        border-top: 0.5px solid rgba(255, 255, 255, 0.08);
      }
      .nm2 {
        flex: 1;
        min-width: 0;
        font-size: 14px;
        font-weight: 600;
      }
      select {
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 8px;
        padding: 7px 10px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13px;
      }
      .sw {
        flex: none;
        width: 46px;
        height: 28px;
        border-radius: 14px;
        border: 0;
        background: rgba(255, 255, 255, 0.16);
        position: relative;
        cursor: pointer;
      }
      .sw span {
        position: absolute;
        top: 3px;
        left: 3px;
        width: 22px;
        height: 22px;
        border-radius: 50%;
        background: #fff;
        transition: left 0.15s;
      }
      .sw.on {
        background: #3ec77e;
      }
      .sw.on span {
        left: 21px;
      }
      .seg {
        display: inline-flex;
        background: rgba(255, 255, 255, 0.07);
        border-radius: 10px;
        padding: 3px;
        gap: 2px;
      }
      .seg button {
        border: 0;
        cursor: pointer;
        font: inherit;
        font-size: 13px;
        padding: 5px 10px;
        border-radius: 8px;
        background: transparent;
        color: var(--secondary-text-color);
      }
      .seg button.on {
        background: rgba(255, 255, 255, 0.18);
        color: #fff;
        font-weight: 600;
      }
      .msg {
        margin: 0 0 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
    `],t([tp({attribute:!1})],tY.prototype,"hass",void 0),t([tp()],tY.prototype,"areaId",void 0),t([tu()],tY.prototype,"_v",void 0),t([tu()],tY.prototype,"_msg",void 0),tY=t([tc("proos-room-options")],tY);class tX extends tl{_roomPhoto(t,e){if(e)return e;if(!this._catAsked&&this.hass&&(this._catAsked=!0,this.hass.fetchWithAuth("/api/proos/rooms/photos").then(t=>t.ok?t.json():null).then(t=>{t&&(this._cat={catalog:t.catalog||[],default:"string"==typeof t.default?t.default:""})}).catch(()=>void 0)),!this._cat)return null;let s=String(t||"").toLowerCase().replace(/[^a-z0-9 ]+/g," ");for(let t of this._cat.catalog)for(let e of t.keywords||[])if(e&&s.includes(e))return t.url;return this._cat.default||null}_avRole(t){let e=new Set;Object.values(this.hass.entities).filter(e=>e.device_id===t).forEach(t=>(t.labels||[]).forEach(t=>e.add(t)));let s=[...e].find(t=>t.startsWith("proos_input_")),i=s?s.slice(12).replace(/_/g," ").toUpperCase():"";if(e.has("proos_display"))return"Display";if(e.has("proos_source"))return["Source",i].filter(Boolean).join(" · ");let a=e.has("proos_tvaudio"),o=e.has("proos_speaker");return a&&o?"TV audio and speakers":a?"TV audio":o?"Speakers":void 0}get _areaId(){return decodeURIComponent(this.areaId||"")}updated(){this._loadTuners();let t=this.hass?.areas[this._areaId];t&&(document.title=`${t.name} – ProOS`)}_avShow(){this._avOpen=!0,history.pushState({proosAv:this._areaId},"",`${location.pathname}?av=1`),window.scrollTo(0,0)}_secShow(t){this._sec=t,history.pushState({proosSec:t},"",`${location.pathname}?sec=${t}`),window.scrollTo(0,0)}connectedCallback(){super.connectedCallback(),window.addEventListener("popstate",this._onPop),location.search.includes("av=1")&&(this._avOpen=!0),this._sec=new URLSearchParams(location.search).get("sec")||"",this._loadTuners()}_loadTuners(){null===this._tuners&&this.hass&&(this._tuners=new Set,this.hass.fetchWithAuth("/api/proos/channels",{cache:"no-store"}).then(t=>t.ok?t.json():null).then(t=>{this._tuners=new Set((t&&t.tuners||[]).map(t=>t.entity_id))}).catch(()=>void 0))}render(){if(!this.hass)return K;let t=this.hass.areas[this._areaId];if(t&&"options"===this._sec)return B`<proos-room-options .hass=${this.hass} .areaId=${this._areaId} @edit-room=${this._edit}></proos-room-options>`;if(t&&("shortcuts"===this._sec||"channels"===this._sec))return B`<proos-dash-rooms .hass=${this.hass} .room=${this._areaId} .onlyView=${this._sec}></proos-dash-rooms>`;if(t&&this._avOpen)return B`<proos-av-setup
          .hass=${this.hass}
          .areaId=${this._areaId}
          .roomName=${t.name}
          @close=${this._avHide}
          @test-room=${this._tOpenDialog}
        ></proos-av-setup>
        ${this._renderTest(t.name)}`;if(!t)return B`<div class="page">
        <a class="pill" href="/config/areas/dashboard">‹ Areas</a>
        <h1>Room not found</h1>
      </div>`;let{devices:e,entities:i,states:a}=this.hass,o=Object.values(e).filter(e=>e.area_id===t.area_id&&!e.disabled_by).sort((t,e)=>(t.name_by_user||t.name||"").localeCompare(e.name_by_user||e.name||"")),r=Object.keys(a).filter(s=>{let a=i[s];return!!a&&(a.area_id??(a.device_id?e[a.device_id]?.area_id:void 0))===t.area_id}),n=r.filter(t=>t.startsWith("scene.")),l=r.filter(t=>t.startsWith("automation.")),d=r.filter(t=>t.startsWith("script.")).sort((t,e)=>String(a[t].attributes.friendly_name||t).localeCompare(String(a[e].attributes.friendly_name||e))),c=r.filter(t=>t.startsWith("light.")&&"on"===a[t].state).length,h=r.filter(t=>t.startsWith("media_player.")).map(t=>a[t]).find(t=>!["off","unavailable","unknown","standby"].includes(t.state)),p=c?1===c?"Lights On":`${c} Lights On`:h?this.hass.formatEntityState(h):"Off",u=t=>{let e=Object.values(i).find(e=>e.device_id===t&&!e.entity_category&&!e.hidden&&a[e.entity_id]);return e?{kind:e.entity_id.split(".")[0].replace("_"," "),text:this.hass.formatEntityState(a[e.entity_id]),on:["on","playing","open"].includes(a[e.entity_id].state)}:void 0};return B`<div class="page">
      <div class="top">
        <a class="pill" href="/config/areas/dashboard">‹ Areas</a>
        <button class="assist" @click=${this._assist}>
          ${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}
        </button>
      </div>
      ${""}
      <div class="hero">
        ${this._roomPhoto(t.name,t.picture)?B`<img src=${this._roomPhoto(t.name,t.picture)} alt="" />`:B`<div class="nopic"></div>`}
        <div class="shade"></div>
        <div class="herotext">
          <div class="eyebrow">
            ${Array.isArray(t.labels)&&t.labels.includes("dashboard_system")?"HOME":"ROOM"}
          </div>
          <div class="name">${t.name}</div>
          <div class="chips">
            <span class="hchip">${o.length} ${1===o.length?"device":"devices"}</span>
            ${t.floor_id&&this.hass.floors[t.floor_id]?B`<span class="hchip">${this.hass.floors[t.floor_id].name}</span>`:K}
            ${p?B`<span class="hchip">${p}</span>`:K}
          </div>
        </div>
        <button class="btn edit" @click=${this._edit}>
          <ha-svg-icon .path=${"M20.71,7.04C21.1,6.65 21.1,6 20.71,5.63L18.37,3.29C18,2.9 17.35,2.9 16.96,3.29L15.12,5.12L18.87,8.87M3,17.25V21H6.75L17.81,9.93L14.06,6.18L3,17.25Z"}></ha-svg-icon> ${this.hass.localize("ui.common.edit")}
        </button>
      </div>
      <div class="cols">
        <div>
          <div class="head">
            <span>Devices</span>
          </div>
          <div class="list">
            ${o.length?o.map(t=>{let e=u(t.id),i=this._avRole(t.id),a=i?.startsWith("Display")?"M21,17H3V5H21M21,3H3A2,2 0 0,0 1,5V17A2,2 0 0,0 3,19H8V21H16V19H21A2,2 0 0,0 23,17V5A2,2 0 0,0 21,3Z":i?.startsWith("Source")?"M6,22H18L12,16M21,3H3A2,2 0 0,0 1,5V17A2,2 0 0,0 3,19H7V17H3V5H21V17H17V19H21A2,2 0 0,0 23,17V5A2,2 0 0,0 21,3Z":i?"M12,12A3,3 0 0,0 9,15A3,3 0 0,0 12,18A3,3 0 0,0 15,15A3,3 0 0,0 12,12M12,20A5,5 0 0,1 7,15A5,5 0 0,1 12,10A5,5 0 0,1 17,15A5,5 0 0,1 12,20M12,4A2,2 0 0,1 14,6A2,2 0 0,1 12,8C10.89,8 10,7.1 10,6C10,4.89 10.89,4 12,4M17,2H7C5.89,2 5,2.89 5,4V20A2,2 0 0,0 7,22H17A2,2 0 0,0 19,20V4C19,2.89 18.1,2 17,2Z":"M3 6H21V4H3C1.9 4 1 4.9 1 6V18C1 19.1 1.9 20 3 20H7V18H3V6M13 12H9V13.78C8.39 14.33 8 15.11 8 16C8 16.89 8.39 17.67 9 18.22V20H13V18.22C13.61 17.67 14 16.88 14 16S13.61 14.33 13 13.78V12M11 17.5C10.17 17.5 9.5 16.83 9.5 16S10.17 14.5 11 14.5 12.5 15.17 12.5 16 11.83 17.5 11 17.5M22 8H16C15.5 8 15 8.5 15 9V19C15 19.5 15.5 20 16 20H22C22.5 20 23 19.5 23 19V9C23 8.5 22.5 8 22 8M21 18H17V10H21V18Z";return B`<a
                      class="row"
                      href=${`/config/proos-device/${t.id}`}
                    >
                      <span class="ricon"
                        ><ha-svg-icon .path=${a}></ha-svg-icon
                      ></span>
                      <span class="rtext"
                        ><span class="rname">${t.name_by_user||t.name}</span
                        ><span class="rline"
                          >${(i?[i,i.startsWith("Source")?void 0:t.manufacturer||t.model]:[e?.kind,t.model]).filter(Boolean).join(" · ")}</span
                        ></span
                      >
                      ${e?B`<span class="chip ${e.on?"green":""}">${e.text}</span>`:K}
                      <ha-svg-icon
                        class="chev"
                        .path=${s}
                      ></ha-svg-icon>
                    </a>`}):B`<div class="empty">No devices in this room yet.</div>`}
          </div>
        </div>
        <div>
          <div class="head">In This Area</div>
          <div class="list">
            ${this.hass.user?.is_admin?B`<button class="row rowbtn" @click=${this._avShow}>
                      <span class="ricon blue"
                        ><ha-svg-icon .path=${"M8 13C6.14 13 4.59 14.28 4.14 16H2V18H4.14C4.59 19.72 6.14 21 8 21S11.41 19.72 11.86 18H22V16H11.86C11.41 14.28 9.86 13 8 13M8 19C6.9 19 6 18.1 6 17C6 15.9 6.9 15 8 15S10 15.9 10 17C10 18.1 9.1 19 8 19M19.86 6C19.41 4.28 17.86 3 16 3S12.59 4.28 12.14 6H2V8H12.14C12.59 9.72 14.14 11 16 11S19.41 9.72 19.86 8H22V6H19.86M16 9C14.9 9 14 8.1 14 7C14 5.9 14.9 5 16 5S18 5.9 18 7C18 8.1 17.1 9 16 9Z"}></ha-svg-icon
                      ></span>
                      <span class="rtext"
                        ><span class="rname">AV Setup</span
                        ><span class="rline"
                          >What each device does in this room</span
                        ></span
                      >
                      <ha-svg-icon
                        class="chev"
                        .path=${s}
                      ></ha-svg-icon>
                    </button>
                    ${o.some(t=>(this._avRole(t.id)||"").startsWith("Display"))?B`<button
                            class="row rowbtn"
                            @click=${this._tOpenDialog}
                          >
                            <span class="ricon blue"
                              ><ha-svg-icon
                                .path=${"M3,5H9V11H3V5M5,7V9H7V7H5M11,7H21V9H11V7M11,15H21V17H11V15M5,20L1.5,16.5L2.91,15.09L5,17.17L9.59,12.59L11,14L5,20Z"}
                              ></ha-svg-icon
                            ></span>
                            <span class="rtext"
                              ><span class="rname">Test the Room</span
                              ><span class="rline"
                                >Run each activity and read every device
                                back</span
                              ></span
                            >
                            <ha-svg-icon
                              class="chev"
                              .path=${s}
                            ></ha-svg-icon>
                          </button>`:K}
                    ${o.some(t=>/^(Display|Source)/.test(this._avRole(t.id)||""))?B`<button class="row rowbtn" @click=${()=>this._secShow("shortcuts")}>
                            <span class="ricon blue"><ha-svg-icon .path=${"M16,20H20V16H16M16,14H20V10H16M10,8H14V4H10M16,8H20V4H16M10,14H14V10H10M4,14H8V10H4M4,20H8V16H4M10,20H14V16H10M4,8H8V4H4V8Z"}></ha-svg-icon></span>
                            <span class="rtext"><span class="rname">App Shortcuts</span><span class="rline">The apps this room's screen opens on the homeowner's dashboard</span></span>
                            <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
                          </button>`:K}
                    ${this._tuners&&Object.values(this.hass.entities).some(t=>t.device_id&&o.some(e=>e.id===t.device_id)&&this._tuners.has(t.entity_id))?B`<button class="row rowbtn" @click=${()=>this._secShow("channels")}>
                            <span class="ricon blue"><ha-svg-icon .path=${"M7,13V11H21V13H7M7,19V17H21V19H7M7,7V5H21V7H7M3,8V5H2V4H4V8H3M2,17V16H5V20H2V19H4V18.5H3V17.5H4V17H2M4.25,10A0.75,0.75 0 0,1 5,10.75C5,10.95 4.92,11.14 4.79,11.27L3.12,13H5V14H2V13.08L4,11H2V10H4.25Z"}></ha-svg-icon></span>
                            <span class="rtext"><span class="rname">Channels</span><span class="rline">This room's favourite channels</span></span>
                            <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
                          </button>`:K}
                    <button class="row rowbtn" @click=${()=>this._secShow("options")}>
                      <span class="ricon blue"><ha-svg-icon .path=${"M12,8A4,4 0 0,1 16,12A4,4 0 0,1 12,16A4,4 0 0,1 8,12A4,4 0 0,1 12,8M12,10A2,2 0 0,0 10,12A2,2 0 0,0 12,14A2,2 0 0,0 14,12A2,2 0 0,0 12,10M10,22C9.75,22 9.54,21.82 9.5,21.58L9.13,18.93C8.5,18.68 7.96,18.34 7.44,17.94L4.95,18.95C4.73,19.03 4.46,18.95 4.34,18.73L2.34,15.27C2.21,15.05 2.27,14.78 2.46,14.63L4.57,12.97L4.5,12L4.57,11L2.46,9.37C2.27,9.22 2.21,8.95 2.34,8.73L4.34,5.27C4.46,5.05 4.73,4.96 4.95,5.05L7.44,6.05C7.96,5.66 8.5,5.32 9.13,5.07L9.5,2.42C9.54,2.18 9.75,2 10,2H14C14.25,2 14.46,2.18 14.5,2.42L14.87,5.07C15.5,5.32 16.04,5.66 16.56,6.05L19.05,5.05C19.27,4.96 19.54,5.05 19.66,5.27L21.66,8.73C21.79,8.95 21.73,9.22 21.54,9.37L19.43,11L19.5,12L19.43,13L21.54,14.63C21.73,14.78 21.79,15.05 21.66,15.27L19.66,18.73C19.54,18.95 19.27,19.04 19.05,18.95L16.56,17.95C16.04,18.34 15.5,18.68 14.87,18.93L14.5,21.58C14.46,21.82 14.25,22 14,22H10M11.25,4L10.88,6.61C9.68,6.86 8.62,7.5 7.85,8.39L5.44,7.35L4.69,8.65L6.8,10.2C6.4,11.37 6.4,12.64 6.8,13.8L4.68,15.36L5.43,16.66L7.86,15.62C8.63,16.5 9.68,17.14 10.87,17.38L11.24,20H12.76L13.13,17.39C14.32,17.14 15.37,16.5 16.14,15.62L18.57,16.66L19.32,15.36L17.2,13.81C17.6,12.64 17.6,11.37 17.2,10.2L19.31,8.65L18.56,7.35L16.15,8.39C15.38,7.5 14.32,6.86 13.12,6.62L12.75,4H11.25Z"}></ha-svg-icon></span>
                      <span class="rtext"><span class="rname">Room Options</span><span class="rline">Name, picture, voice replies</span></span>
                      <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
                    </button>`:K}
            <a class="row" href="/config/scene/dashboard">
              <span class="ricon blue"
                ><ha-svg-icon .path=${"M12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2C17.5,2 22,6 22,11A6,6 0 0,1 16,17H14.2C13.9,17 13.7,17.2 13.7,17.5C13.7,17.6 13.8,17.7 13.8,17.8C14.2,18.3 14.4,18.9 14.4,19.5C14.5,20.9 13.4,22 12,22M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20C12.3,20 12.5,19.8 12.5,19.5C12.5,19.3 12.4,19.2 12.4,19.1C12,18.6 11.8,18.1 11.8,17.5C11.8,16.1 12.9,15 14.3,15H16A4,4 0 0,0 20,11C20,7.1 16.4,4 12,4M6.5,10C7.3,10 8,10.7 8,11.5C8,12.3 7.3,13 6.5,13C5.7,13 5,12.3 5,11.5C5,10.7 5.7,10 6.5,10M9.5,6C10.3,6 11,6.7 11,7.5C11,8.3 10.3,9 9.5,9C8.7,9 8,8.3 8,7.5C8,6.7 8.7,6 9.5,6M14.5,6C15.3,6 16,6.7 16,7.5C16,8.3 15.3,9 14.5,9C13.7,9 13,8.3 13,7.5C13,6.7 13.7,6 14.5,6M17.5,10C18.3,10 19,10.7 19,11.5C19,12.3 18.3,13 17.5,13C16.7,13 16,12.3 16,11.5C16,10.7 16.7,10 17.5,10Z"}></ha-svg-icon
              ></span>
              <span class="rtext"
                ><span class="rname">Scenes</span
                ><span class="rline"
                  >${n.length?n.map(t=>a[t].attributes.friendly_name).join(" · "):"None in this room"}</span
                ></span
              >
              <span class="count">${n.length}</span>
              <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
            </a>
            <a class="row" href="/config/script/dashboard">
              <span class="ricon"
                ><ha-svg-icon .path=${"M17.8,20C17.4,21.2 16.3,22 15,22H5C3.3,22 2,20.7 2,19V18H5L14.2,18C14.6,19.2 15.7,20 17,20H17.8M19,2C20.7,2 22,3.3 22,5V6H20V5C20,4.4 19.6,4 19,4C18.4,4 18,4.4 18,5V18H17C16.4,18 16,17.6 16,17V16H5V5C5,3.3 6.3,2 8,2H19M8,6V8H15V6H8M8,10V12H14V10H8Z"}></ha-svg-icon
              ></span>
              <span class="rtext"
                ><span class="rname"
                  >${this.hass.localize("ui.panel.config.script.caption")||"Scripts"}</span
                ><span class="rline"
                  >${d.length?d.map(e=>String(a[e].attributes.friendly_name||e).replace(RegExp(`^ProOS \xb7 ${t.name.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")} \xb7 `),"")).join(" · "):"None in this room"}</span
                ></span
              >
              <span class="count">${d.length}</span>
              <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
            </a>
            <a class="row" href="/config/automation/dashboard">
              <span class="ricon"
                ><ha-svg-icon .path=${"M17.5 15.5C17.5 16.61 16.61 17.5 15.5 17.5S13.5 16.61 13.5 15.5 14.4 13.5 15.5 13.5 17.5 14.4 17.5 15.5M8.5 13.5C7.4 13.5 6.5 14.4 6.5 15.5S7.4 17.5 8.5 17.5 10.5 16.61 10.5 15.5 9.61 13.5 8.5 13.5M23 15V18C23 18.55 22.55 19 22 19H21V20C21 21.11 20.11 22 19 22H5C3.9 22 3 21.11 3 20V19H2C1.45 19 1 18.55 1 18V15C1 14.45 1.45 14 2 14H3C3 10.13 6.13 7 10 7H11V5.73C10.4 5.39 10 4.74 10 4C10 2.9 10.9 2 12 2S14 2.9 14 4C14 4.74 13.6 5.39 13 5.73V7H14C17.87 7 21 10.13 21 14H22C22.55 14 23 14.45 23 15M21 16H19V14C19 11.24 16.76 9 14 9H10C7.24 9 5 11.24 5 14V16H3V17H5V20H19V17H21V16Z"}></ha-svg-icon
              ></span>
              <span class="rtext"
                ><span class="rname">Automations</span
                ><span class="rline"
                  >${l.length?l.map(t=>a[t].attributes.friendly_name).join(" · "):"None in this room"}</span
                ></span
              >
              <span class="count">${l.length}</span>
              <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
            </a>
            <a class="row" href=${`/history?area_id=${t.area_id}&back=1`}>
              <span class="ricon"
                ><ha-svg-icon .path=${"M12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22C6.47,22 2,17.5 2,12A10,10 0 0,1 12,2M12.5,7V12.25L17,14.92L16.25,16.15L11,13V7H12.5Z"}></ha-svg-icon
              ></span>
              <span class="rtext"
                ><span class="rname"
                  >${this.hass.localize("panel.history")}</span
                ><span class="rline"
                  >What this room's devices have been doing</span
                ></span
              >
              <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
            </a>
          </div>
        </div>
      </div>
      ${this._renderTest(t.name)}
    </div>`}disconnectedCallback(){super.disconnectedCallback(),window.removeEventListener("popstate",this._onPop),this._tStop()}_tStop(){this._tTimer&&window.clearTimeout(this._tTimer),this._tTimer=void 0}async _tRead(){try{this._tRun=await this._core(`rooms/${encodeURIComponent(this._areaId)}/prove`),this._tErr=""}catch(t){this._tErr=t.message}this._tStop(),this._tOpen&&this._tRun?.state==="running"&&(this._tTimer=window.setTimeout(()=>this._tRead(),1500))}_tOpenDialog(){this._tOpen=!0,this._tRun=void 0,this._tErr="",this._tRead()}_tClose(){this._tRun?.state==="running"&&window.confirm("Stop the test now? The room will be turned off.\n\nChoose Cancel to keep it running — reopen Test the Room to see it.")&&this._tStopRun(),this._tOpen=!1,this._tFix=void 0,this._tStop()}async _tStart(){this._tBusy=!0,this._tErr="";try{await this._core(`rooms/${encodeURIComponent(this._areaId)}/aitest`,{}),await this._tRead()}catch(t){this._tErr=t.message}this._tBusy=!1}_tNo(t){if(this._tRun?.mode==="ai")return void this._tAnswer(!1);let e=String(t?.step||t?.alias||this._tRun?.current||"this step");this._tFix={alias:e,question:String(t?.question||""),words:""},this._tAnswer(!1)}async _tWitness(t){try{await this._core(`rooms/${encodeURIComponent(this._areaId)}/prove/witness`,{step:t})}catch(t){this._tErr=t.message}this._tRead()}async _tAnswer(t){let e=this._tRun?.asking;if(e){try{await this._core(`rooms/${encodeURIComponent(this._areaId)}/prove/answer`,{id:e.id,yes:t})}catch(t){this._tErr=t.message}this._tRead()}}_renderTest(t){if(!this._tOpen)return K;let e=this._tRun,s=e?.state==="running",i=e?.steps||[],a=e?.plan||[],o=t=>String(t||"").replace(/^ProOS\s*·\s*[^·]+·\s*/,""),r=i.map(t=>({alias:o(t.alias),step:t}));s&&(e.current&&!i.some(t=>t.alias===e.current)&&r.push({alias:e.current,now:!0}),a.filter(t=>!r.some(e=>e.alias.startsWith(t))).forEach(t=>r.push({alias:t})));let n=e?.mode==="ai",l=n?(e.log||[]).slice(-8):[],d=e?.asking?.until?Math.max(0,Math.round(e.asking.until-Date.now()/1e3)):0,c=n?e.report:void 0,h=e?.phase||"",p=e?s&&n?({devices:"Step 1 of 3 · Getting to know the devices",testing:"Step 2 of 3 · Testing every activity",fixing:"Step 3 of 3 · Assist is fixing what didn't pass"})[h]||"Testing this room":s?"ProOS is running each activity and reading every device back. The room ends off.":"done"===e.state?`${e.passed??0} of ${e.total??i.length} passed. The room was left off.`:"error"===e.state?e.error:"stopped"===e.state?"Stopped. The room was turned off.":"ProOS gets to know this room's devices, runs every activity from the room's off and from each other, reading every device back, and Assist fixes anything that doesn't pass — asking you only what can't be read. The TV and speakers will turn on and change while it runs, and the room ends off.":"Asking ProOS…";return B`<ha-dialog
      .open=${this._tOpen}
      header-title="Test the Room"
      header-subtitle=${t}
      @closed=${this._tClose}
    >
      <div class="avbody">
        <div class="avnote avlead">${p}</div>
        ${n&&(e.devices||[]).length?B`<div class="task"><div class="taskq">What ProOS knows about the devices</div>
              ${(e.devices||[]).slice(0,12).map(t=>B`<div class="rline"><b>${t.device}</b> — ${t.text} <span class="tsrc">${t.source}</span></div>`)}</div>`:K}
        ${s&&l.length?B`<div class="tlog"><div class="tl now">${l[l.length-1].text}</div></div>`:K}
        ${c&&(c.changed||[]).length?B`<div class="task"><div class="taskq">What Assist changed</div>
                ${(c.changed||[]).map(t=>B`<div class="rline">${o(t)}</div>`)}</div>`:K}
        ${r.length?B`<div class="list avlist">
                ${r.map(t=>B`<div class="row avrow trow ${t.now?"now":""}">
                      <span class="ricon">${(t=>{if(t.now)return B`<ha-spinner size="small"></ha-spinner>`;if(!t.step)return B`<ha-svg-icon
          class="tq"
          .path=${"M12,20A8,8 0 0,1 4,12A8,8 0 0,1 12,4A8,8 0 0,1 20,12A8,8 0 0,1 12,20M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2Z"}
        ></ha-svg-icon>`;let e=t.step.status||(t.step.ok?"passed":"unconfirmed");return"passed"===e||"witnessed"===e||"fixed"===e?B`<ha-svg-icon class="tok" .path=${"M12 2C6.5 2 2 6.5 2 12S6.5 22 12 22 22 17.5 22 12 17.5 2 12 2M10 17L5 12L6.41 10.59L10 14.17L17.59 6.58L19 8L10 17Z"}></ha-svg-icon>`:"failed"===e?B`<ha-svg-icon
              class="tbad"
              .path=${"M12,2C17.53,2 22,6.47 22,12C22,17.53 17.53,22 12,22C6.47,22 2,17.53 2,12C2,6.47 6.47,2 12,2M15.59,7L12,10.59L8.41,7L7,8.41L10.59,12L7,15.59L8.41,17L12,13.41L15.59,17L17,15.59L13.41,12L17,8.41L15.59,7Z"}
            ></ha-svg-icon>`:B`<ha-svg-icon
              class="tq amber"
              .path=${"M15.07,11.25L14.17,12.17C13.45,12.89 13,13.5 13,15H11V14.5C11,13.39 11.45,12.39 12.17,11.67L13.41,10.41C13.78,10.05 14,9.55 14,9C14,7.89 13.1,7 12,7A2,2 0 0,0 10,9H8A4,4 0 0,1 12,5A4,4 0 0,1 16,9C16,9.88 15.64,10.67 15.07,11.25M13,19H11V17H13M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12C22,6.47 17.5,2 12,2Z"}
            ></ha-svg-icon>`})(t)}</span>
                      <span class="rtext"
                        ><span class="rname">${t.alias}</span
                        ><span class="rline">${(t=>{if(t.now)return"Testing now";if(!t.step)return"Waiting";let e=t.step.status||(t.step.ok?"passed":"unconfirmed"),s=t.step.final?.error,i=[...t.step.rest_failed||[],...t.step.failed||[]].map(t=>"string"==typeof t?t:`${t.what} read ${t.reading}`).slice(0,2).join(", "),a=t.step.tries||[];return[tX._T_WORDS[e]||e,null!=t.step.seconds?`${t.step.seconds}s`:"","passed"!==e&&"fixed"!==e&&"witnessed"!==e&&i?i:"","passed"!==e&&!i&&s?s:"",a.length?`Assist tried ${a.length} of 3`:""].filter(t=>!!t).join(" · ")})(t)}</span></span
                      >
                    </div>`)}
              </div>`:K}
        ${s&&e.asking?B`<div class="task">
                <div class="taskq">${e.asking.question}</div>
                ${d?B`<div class="rline">Waiting for your answer · ${Math.floor(d/60)}:${String(d%60).padStart(2,"0")} left</div>`:K}
                <div class="avchips tbtns">
                  <button class="avchip on" @click=${()=>this._tAnswer(!0)}>
                    Yes
                  </button>
                  <button class="avchip" @click=${()=>this._tNo(e.asking)}>
                    No
                  </button>
                </div>
              </div>`:K}
        ${!this._tFix&&e&&!s&&("done"===e.state||"stopped"===e.state)?i.map((t,e)=>({st:t,i:e})).filter(({st:t})=>!["passed","witnessed","fixed"].includes(t.status||(t.ok?"passed":"unconfirmed"))).slice(0,4).map(({st:t,i:e})=>B`<div class="task"><div class="taskq">${o(t.alias)} didn't pass</div>
                    <div class="avchips tbtns">
                      <button class="avchip on" @click=${()=>this._tWitness(e)}>It's working</button>
                      <button class="avchip" @click=${()=>this._tFix={alias:o(t.alias),question:t.question||"",words:""}}>Tell Assist what you see</button>
                    </div></div>`):K}
        ${this._tFix?B`<div class="task">
                <div class="taskq">What do you see with ${this._tFix.alias}?</div>
                ${this._tFix.reply?B`<div class="treply">${this._tFix.reply}</div>
                      <div class="avchips tbtns"><button class="avchip" @click=${()=>this._tFix=void 0}>Done</button></div>`:this._tFix.busy?B`<div class="avnote">Assist is changing it and testing — the TV and speakers will turn on and off…</div>`:B`<input
                          class="tin"
                          placeholder="e.g. it's on the wrong input"
                          .value=${this._tFix.words}
                          @input=${t=>this._tFix={...this._tFix,words:t.target.value}}
                        />
                        <div class="avchips tbtns">
                          <button class="avchip on" ?disabled=${!this._tFix.words.trim()} @click=${this._tFixSend}>Send to Assist</button>
                          <button class="avchip" @click=${()=>this._tFix=void 0}>Not now</button>
                        </div>`}
              </div>`:K}
        ${this._tErr?B`<div class="averr">${this._tErr}</div>`:K}
      </div>
      <ha-dialog-footer slot="footer">
        <ha-button
          slot="secondaryAction"
          appearance="plain"
          @click=${this._tClose}
        >
          ${this.hass.localize("ui.common.close")}
        </ha-button>
        ${s&&n?B`<ha-button slot="secondaryAction" appearance="plain" @click=${this._tStopRun}>Stop</ha-button>`:K}
        <ha-button
          slot="primaryAction"
          .disabled=${!e||s||this._tBusy}
          @click=${this._tStart}
        >
          ${e&&"never_run"!==e.state?"Test again":"Start"}
        </ha-button>
      </ha-dialog-footer>
    </ha-dialog>`}async _core(t,e){let s=await this.hass.fetchWithAuth(`/api/proos/${t}`,{method:void 0===e?"GET":"POST",headers:{"Content-Type":"application/json"},body:void 0===e?void 0:JSON.stringify(e)}),i={};try{i=await s.json()}catch(t){i={}}if(!s.ok)throw Error(i.error||i.message||(502===s.status?"ProOS Core is not answering":`ProOS answered ${s.status}`));return i}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}_edit(){let t=this.hass.areas[this._areaId];t&&(0,tg.showAreaRegistryDetailDialog)(this,{entry:t,updateEntry:async e=>{await (0,tb.updateAreaRegistryEntry)(this.hass.callWS,t.area_id,e)}})}constructor(...t){super(...t),this.narrow=!1,this._cat=null,this._catAsked=!1,this._avOpen=!1,this._sec="",this._tuners=null,this._tOpen=!1,this._tErr="",this._tBusy=!1,this._avHide=()=>{this._avOpen&&(this._avOpen=!1,location.search.includes("av=1")&&history.back())},this._onPop=()=>{let t=location.search.includes("av=1");t!==this._avOpen&&(this._avOpen=t),this._sec=new URLSearchParams(location.search).get("sec")||""},this._tStopRun=async()=>{try{await this._core(`rooms/${encodeURIComponent(this._areaId)}/aitest/stop`,{})}catch(t){this._tErr=t.message}this._tRead()},this._tFixSend=async()=>{let t=this._tFix;if(!t||!t.words.trim())return;let e=this.hass.areas[this._areaId]?.name||this._areaId,s=`In the ${e}, ${t.alias} failed in Test the Room`+(t.question?` (the installer answered No to "${t.question}")`:"")+`. The installer says: ${t.words.trim()}. Change that activity so it works, run it again to test it, and tell me what you changed.`;this._tFix={...t,busy:!0};try{let e=await this._core("assist/chat",{session:`test-${this._areaId}-${Date.now()}`,text:s,area_id:this._areaId,consent:"tapped"});this._tFix={...t,busy:!1,reply:String(e.reply||e.error||"Assist gave no answer")}}catch(e){this._tFix={...t,busy:!1,reply:e.message||String(e)}}}}}tX._T_WORDS={passed:"Passed",witnessed:"You saw it",fixed:"Fixed by Assist",failed:"Failed",unconfirmed:"Not confirmed"},tX.styles=[tA,d`
      .hero {
        position: relative;
        height: var(--r-room-hero-h, 230px); /* 2212 (Dave 29 Dec 17:31): 1.0's room hero height, from the rulebook file */
        border-radius: 22px;
        overflow: hidden;
        margin: 16px 0 24px;
        background: #17181c;
      }
      .hero img {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
      .nopic {
        position: absolute;
        inset: 0;
        background: linear-gradient(160deg, #262b45, #131419 70%);
      }
      .shade {
        position: absolute;
        inset: 0;
        background: linear-gradient(
          180deg,
          rgba(0, 0, 0, 0.05),
          rgba(0, 0, 0, 0.7)
        );
      }
      .herotext {
        position: absolute;
        left: 22px;
        bottom: 18px;
      }
      .eyebrow {
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        color: #c9cbd3;
      }
      .name {
        font-size: 36px;
        font-weight: 700;
        margin-bottom: 8px;
      }
      .chips {
        display: flex;
        gap: 8px;
      }
      .hchip {
        padding: 4px 10px;
        border-radius: 10px;
        background: rgba(0, 0, 0, 0.55);
        font-size: 13px;
        font-weight: 600;
      }
      .edit {
        position: absolute;
        right: 18px;
        bottom: 18px;
        background: rgba(0, 0, 0, 0.55);
      }
      .edit ha-svg-icon {
        --mdc-icon-size: 16px;
      }
      .hchip.green {
        background: rgba(40, 120, 80, 0.75);
      }
      .count {
        color: var(--secondary-text-color);
        font-size: 14px;
      }
      /* 2232: Test the Room → Assist */
      .tin {
        width: 100%;
        box-sizing: border-box;
        font: inherit;
        font-size: 14px;
        padding: 10px 12px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.14);
        color: var(--primary-text-color);
        margin: 6px 0;
      }
      .treply {
        font-size: 14px;
        line-height: 1.45;
        white-space: pre-wrap;
        padding: 10px 12px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.05);
        margin: 6px 0;
      }
      .tfixlink {
        display: block;
        margin-top: 8px;
      }
      /* AV Setup (register 2088) */
      .head .lk {
        border: 0;
        background: none;
        padding: 0;
        font: inherit;
        font-size: 14px;
        font-weight: 600;
        color: #4d63ff;
        cursor: pointer;
      }
      /* AV Setup and Test the Room are rows of the room's own list (Dave 25 Dec 18:59), drawn as its other rows */
      button.row.rowbtn {
        width: 100%;
        border: none;
        border-bottom: 1px solid #23242a;
        background: transparent;
        margin: 0;
        font: inherit;
        color: inherit;
        text-align: left;
        cursor: pointer;
      }
      button.row.rowbtn:hover {
        background: var(--ha-card-background, #1c1d22);
      }
      .lks {
        display: inline-flex;
        gap: 18px;
      }
      /* 2315: what Assist is doing, live */
      .tlog { margin: 8px 0; display: flex; flex-direction: column; gap: 4px; }
      .tl { font-size: 13px; color: var(--secondary-text-color); line-height: 1.35; }
      .tl.changed, .tl.asked { color: var(--primary-text-color); }
      .tl.error { color: var(--error-color); }
      .tl.now { color: var(--primary-text-color); font-weight: 500; }
      .tsrc { font-size: 11px; color: var(--secondary-text-color); border: 1px solid var(--divider-color); border-radius: 8px; padding: 0 6px; margin-left: 4px; }
      /* Test the Room (register 2096) */
      .trow ha-svg-icon {
        --mdc-icon-size: 22px;
      }
      .trow .tok {
        color: #3ccf91;
      }
      .trow .tbad {
        color: #ff8a80;
      }
      .trow .tq {
        color: var(--secondary-text-color);
      }
      .trow .tq.amber {
        color: #f5b342;
      }
      .trow {
        animation: tin 0.36s cubic-bezier(0.3, 1.2, 0.4, 1) both;
      }
      @keyframes tin {
        from {
          opacity: 0;
          transform: translateY(4px);
        }
      }
      .task {
        margin-top: 4px;
        padding: 14px;
        border-radius: 14px;
        background: #1c1d22;
        border: 1px solid #2b2d35;
        animation: tin 0.36s cubic-bezier(0.3, 1.2, 0.4, 1) both;
      }
      .taskq {
        font-size: 14.5px;
        font-weight: 600;
        margin-bottom: 12px;
      }
      .avchips.tbtns {
        /* 2232: the answer buttons were drawn see-through — .avchips (later, same weight) set opacity 0 */
        opacity: 1;
        transform: none;
      }
      /* on a phone the platform opens a dialog full screen: nothing here may be wider than the screen */
      @media (min-width: 600px) {
        .avbody {
          min-width: 460px;
        }
      }
      .avlist {
        margin-bottom: 12px;
      }
      .avnote.avlead {
        padding: 0 2px 12px;
      }
      .avrow .btn {
        margin-inline-start: auto;
      }
      .avpick {
        display: grid;
        grid-template-rows: 0fr;
        transition: grid-template-rows 0.42s cubic-bezier(0.3, 1.2, 0.4, 1);
      }
      .avpick.open {
        grid-template-rows: 1fr;
      }
      .avpick-in {
        overflow: hidden;
        padding-inline-start: 52px;
      }
      .avpick.open .avpick-in {
        padding-bottom: 14px;
      }
      .avchips {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        opacity: 0;
        transform: translateY(-4px);
        transition:
          opacity 0.3s ease 0.08s,
          transform 0.3s ease 0.08s;
      }
      .avpick.open .avchips {
        opacity: 1;
        transform: none;
      }
      .avchip {
        border: 1px solid #2b2d35;
        background: #1c1d22;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13.5px;
        font-weight: 600;
        padding: 7px 12px;
        border-radius: 10px;
        cursor: pointer;
        transition:
          background 0.2s,
          border-color 0.2s;
      }
      .avchip.on {
        background: #2139f0;
        border-color: #2139f0;
        color: #fff;
      }
      .avsub {
        margin: 12px 0 8px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .avnote {
        font-size: 13.5px;
        color: var(--secondary-text-color);
        padding: 2px 2px 4px;
      }
      .averr {
        margin-top: 8px;
        font-size: 13.5px;
        color: #ff8a80;
      }
      /* 2218 (Dave 29 Dec 22:17, 1.0's room page on his closed Duo): on a phone the picture is 1.0's phone height
         (pro.html @media max-width 700: .px-hero 200), from the rulebook file */
      @media (max-width: 700px) {
        .hero {
          height: var(--r-ph-room-hero-h, 200px);
        }
      }
      @media (prefers-reduced-motion: reduce) {
        .avpick,
        .avchips {
          transition: none;
        }
        .trow,
        .task {
          animation: none;
        }
      }
    `],t([tp({attribute:!1})],tX.prototype,"hass",void 0),t([tp({type:Boolean})],tX.prototype,"narrow",void 0),t([tp({attribute:!1})],tX.prototype,"areaId",void 0),t([tu()],tX.prototype,"_cat",void 0),t([tu()],tX.prototype,"_avOpen",void 0),t([tu()],tX.prototype,"_sec",void 0),t([tu()],tX.prototype,"_tuners",void 0),t([tu()],tX.prototype,"_tOpen",void 0),t([tu()],tX.prototype,"_tRun",void 0),t([tu()],tX.prototype,"_tErr",void 0),t([tu()],tX.prototype,"_tBusy",void 0),t([tu()],tX.prototype,"_tFix",void 0),tX=t([tc("proos-room")],tX);let t1="conversation.proos_assist";class t0 extends tl{connectedCallback(){super.connectedCallback();let t=document.querySelector("home-assistant")?.shadowRoot?.querySelector("home-assistant-main")?.shadowRoot;if(t&&!t.getElementById("proos-assist-own-bar")){let e=document.createElement("style");e.id="proos-assist-own-bar",e.textContent=".pro-assist,.pro-assist-fade{display:none!important}",t.appendChild(e)}this._loadNoticed()}async _loadNoticed(){try{let t=await this.hass.fetchWithAuth("/api/proos/assist/suggestions",{cache:"no-store"});this._noticed=t.ok?await t.json():void 0}catch(t){this._noticed=void 0}}_renderNoticed(){let t=this._noticed;if(!t)return K;let e=t.suggestions||[],s=t.answered||[],i={yes:"Said yes",later:"Not now",never:"Never"},a=(t,e)=>{let s,i;return B`<div class="sg"><div class="sg-t">${t.text||""}</div><div class="sg-e">${"Seen on "+((s=t.evidence||{}).days||0)+" day"+(1===s.days?"":"s")+" · "+(s.count||0)+" time"+(1===s.count?"":"s")+(s.part_of_day?" · "+s.part_of_day+(s.day_type&&"any day"!==s.day_type?", "+s.day_type:""):"")+(s.last_seen?" · last "+((i=s.last_seen)?new Date(1e3*i).toLocaleDateString(void 0,{weekday:"short",day:"numeric",month:"short"}):""):"")}${e?" · "+e:""}</div></div>`};return B`<div class="noticed">
      <div class="nh">Pro Assist noticed</div>
      ${!e.length&&!s.length?B`<div class="sg-e">${t.rooms_with_habits?"Nothing to offer yet.":"No room has a habit yet — it takes three separate days of use."}</div>`:B`${e.length?B`<div class="grp">Waiting for an answer</div>${e.map(t=>a(t,""))}`:K}
          ${s.length?B`<div class="grp">Answered</div>${s.map(t=>a(t,(i[t.answer]||t.answer)+(t.by?" — "+t.by:"")))}`:K}`}
    </div>`}disconnectedCallback(){super.disconnectedCallback(),document.querySelector("home-assistant")?.shadowRoot?.querySelector("home-assistant-main")?.shadowRoot?.getElementById("proos-assist-own-bar")?.remove()}updated(){document.title="Assist – ProOS",this._chat&&(this._chat.scrollTop=this._chat.scrollHeight)}render(){if(!this.hass)return K;let t=!!this.hass.states[t1];return B`<div class="page">
      <div class="top"></div>
      <div class="titlerow">
        <div>
          <h1>Assist</h1>
          <div class="sub">${t?"Ask about this home, or ask it to do something":"ProOS Assist is starting on this home"}</div>
        </div>
      </div>
      <div class="chat">
        ${this._lines.length?this._lines.map(t=>B`<div class=${t.who}>${t.text}</div>`):B`<div class="hint">Try “What’s on in the Family Room?” or “Why didn’t the TV come on?”</div>${this._renderNoticed()}`}
        ${this._busy?B`<div class="it thinking">…</div>`:K}
      </div>
      <form class="askbar" @submit=${this._send}>
        <input id="ask" autocomplete="off" placeholder="Ask Assist anything…" ?disabled=${this._busy||!t} />
        <button type="submit" class="ib" title="Send" ?disabled=${this._busy||!t}><ha-svg-icon .path=${"M2,21L23,12L2,3V10L17,12L2,14V21Z"}></ha-svg-icon></button>
        <button type="button" class="ib ${this._hearing?"on":""}" title="Speak" @click=${this._voice} ?disabled=${!t}>
          <ha-svg-icon .path=${"M12,2A3,3 0 0,1 15,5V11A3,3 0 0,1 12,14A3,3 0 0,1 9,11V5A3,3 0 0,1 12,2M19,11C19,14.53 16.39,17.44 13,17.93V21H11V17.93C7.61,17.44 5,14.53 5,11H7A5,5 0 0,0 12,16A5,5 0 0,0 17,11H19Z"}></ha-svg-icon>
        </button>
      </form>
    </div>`}async _send(t,e=!1){t?.preventDefault();let s=(this._ask?.value||"").trim();if(s&&!this._busy){this._ask.value="",this._lines=[...this._lines,{who:"me",text:s}],this._busy=!0;try{let t=await this.hass.callWS({type:"conversation/process",text:s,conversation_id:this._conversationId,language:this.hass.language,agent_id:t1});this._conversationId=t?.conversation_id||this._conversationId;let i=t?.response?.speech?.plain?.speech||"";this._lines=[...this._lines,{who:i?"it":"err",text:i||"Assist gave no answer."}],e&&i&&this._say(i)}catch(t){this._lines=[...this._lines,{who:"err",text:t?.message||"Assist could not be reached."}]}finally{this._busy=!1,this._ask?.focus()}}}_bridge(){return window.webkit?.messageHandlers?.proos}_voice(){let t=this._bridge();if(!t)return void(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"preferred",start_listening:!0});if(this._hearing)return void t.postMessage("mic:stop");this._audio?.pause();let e=[],s=new Set,i=t=>{let i=String(t||"").trim();i&&!s.has(i)&&(s.add(i),e.push(i))};Object.values(this.hass.areas||{}).forEach(t=>i(t?.name)),Object.values(this.hass.states||{}).forEach(t=>i(t?.attributes?.friendly_name)),window._proosHeard=(t,e,s)=>{if(s){this._hearing=!1,this._lines=[...this._lines,{who:"err",text:s}];return}let i=(t||"").trim();this._ask&&(this._ask.value=i),e&&(this._hearing=!1,i&&this._send(void 0,!0))},this._hearing=!0,t.postMessage("mic:start "+JSON.stringify({names:e.slice(0,300)}))}async _say(t){try{let e=await this.hass.fetchWithAuth("/api/proos/assist/speak",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text:t})});if(!e.ok||this._hearing)return;let s=URL.createObjectURL(await e.blob());this._audio?.pause(),this._audio=new Audio(s),this._audio.onended=()=>URL.revokeObjectURL(s),await this._audio.play()}catch(t){}}constructor(...t){super(...t),this.narrow=!1,this._lines=[],this._busy=!1,this._hearing=!1,this._conversationId=null}}t0.styles=[tA,d`
      .page {
        display: flex;
        flex-direction: column;
        height: 100%;
        box-sizing: border-box;
      }
      .top {
        flex: none;
      }
      .chat {
        flex: 1;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 10px;
        padding: 8px 0 16px;
      }
      .chat > div {
        max-width: 78%;
        padding: 11px 15px;
        border-radius: 18px;
        font-size: 16px;
        line-height: 1.4;
        white-space: pre-wrap;
      }
      .me {
        align-self: flex-end;
        background: #2139f0;
        color: #fff;
      }
      .it,
      .err {
        align-self: flex-start;
        background: var(--ha-card-background, #1c1d22);
      }
      .err {
        color: var(--secondary-text-color);
      }
      .hint {
        align-self: center;
        background: none !important;
        color: var(--secondary-text-color);
      }
      .noticed {
        align-self: stretch;
        max-width: none;
        margin-top: 18px;
        padding: 12px 14px;
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
      }
      .noticed .nh {
        font-size: 13px;
        font-weight: 600;
      }
      .noticed .grp {
        margin-top: 10px;
        font-size: 11px;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        opacity: 0.6;
      }
      .noticed .sg {
        margin-top: 8px;
      }
      .noticed .sg-t {
        font-size: 14px;
      }
      .noticed .sg-e {
        margin-top: 4px;
        font-size: 12px;
        opacity: 0.65;
      }
      .askbar {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 6px 6px 6px 18px;
        border-radius: 26px;
        background: var(--ha-card-background, #1c1d22);
      }
      .askbar input {
        flex: 1;
        border: 0;
        background: none;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 16px;
        outline: none;
        min-width: 0;
      }
      .ib {
        width: 40px;
        height: 40px;
        border-radius: 20px;
        border: 0;
        background: #2139f0;
        color: #fff;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
      }
      .ib.on {
        background: #e5484d;
      }
      .ib:disabled {
        opacity: 0.35;
        cursor: default;
      }
    `],t([tp({attribute:!1})],t0.prototype,"hass",void 0),t([tp({type:Boolean})],t0.prototype,"narrow",void 0),t([tu()],t0.prototype,"_lines",void 0),t([tu()],t0.prototype,"_busy",void 0),t([tu()],t0.prototype,"_hearing",void 0),t([tu()],t0.prototype,"_noticed",void 0),t([t_("#ask")],t0.prototype,"_ask",void 0),t([t_(".chat")],t0.prototype,"_chat",void 0),t0=t([tc("proos-assist")],t0);let t2={trial:"Trial",active:"Active",ended:"Trial ended",suspended:"Suspended"};class t5 extends tl{connectedCallback(){super.connectedCallback(),this._load(),this._timer=window.setInterval(()=>this._load(),2e4)}willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}disconnectedCallback(){super.disconnectedCallback(),this._timer&&window.clearInterval(this._timer)}updated(){document.title="ProOS Connect – ProOS"}async _load(){if(this.hass)try{let t=await this.hass.fetchWithAuth("/api/proos/connect"),e=await t.json().catch(()=>({}));if(!t.ok||e.error)throw Error(e.error||`ProOS Core answered ${t.status}`);this._r=e,this._err=void 0}catch(t){this._err=t?.message||"ProOS Core did not answer"}}render(){let t;if(!this.hass)return K;let e=this._r,s=e?.status==="approved",i=e&&!s&&("pending"===e.status||"pending"===e.enroll),a=e?.remote?.line,o=e?.remote?.app_url||"",r=e?.plan?t2[e.plan]||e.plan:"",n=e?.trial_ends?new Date(1e3*e.trial_ends):void 0,l=n?Math.max(0,Math.ceil((n.getTime()-Date.now())/864e5)):void 0;return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>ProOS Connect</h1>
          <div class="sub">This home's link to ProOS — remote access and accounts</div>
        </div>
      </div>
      ${""}
      ${(t=(0,tP.proSectionTabs)(window.location.pathname))&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._err&&!e?B`<div class="list"><div class="empty">${this._err}</div></div>`:K}
      ${!e&&!this._err?B`<div class="list"><div class="empty">Reading…</div></div>`:K}
      ${e?B`<div class="head">This Home</div>
            <div class="list">
              <div class="row">
                <span class="ricon ${s?"green":i?"amber":"red"}"
                  ><ha-svg-icon .path=${s?"M13 19C13 19.34 13.04 19.67 13.09 20H6.5C5 20 3.69 19.5 2.61 18.43C1.54 17.38 1 16.09 1 14.58C1 13.28 1.39 12.12 2.17 11.1S4 9.43 5.25 9.15C5.67 7.62 6.5 6.38 7.75 5.43S10.42 4 12 4C13.95 4 15.6 4.68 16.96 6.04C18.32 7.4 19 9.05 19 11C20.15 11.13 21.1 11.63 21.86 12.5C22.37 13.07 22.7 13.71 22.86 14.42C21.82 13.54 20.5 13 19 13C18.89 13 18.79 13 18.68 13C18.62 13 18.56 13 18.5 13H17V11C17 9.62 16.5 8.44 15.54 7.46C14.56 6.5 13.38 6 12 6S9.44 6.5 8.46 7.46C7.5 8.44 7 9.62 7 11H6.5C5.53 11 4.71 11.34 4.03 12.03C3.34 12.71 3 13.53 3 14.5S3.34 16.29 4.03 17C4.71 17.66 5.53 18 6.5 18H13.09C13.04 18.33 13 18.66 13 19M17.75 19.43L16.16 17.84L15 19L17.75 22L22.5 17.25L21.34 15.84L17.75 19.43Z":"M19.8 22.6L17.15 20H6.5Q4.2 20 2.6 18.4T1 14.5Q1 12.58 2.19 11.08 3.38 9.57 5.25 9.15 5.33 8.95 5.4 8.76 5.5 8.57 5.55 8.35L1.4 4.2L2.8 2.8L21.2 21.2M6.5 18H15.15L7.1 9.95Q7.05 10.23 7.03 10.5 7 10.73 7 11H6.5Q5.05 11 4.03 12.03 3 13.05 3 14.5 3 15.95 4.03 17 5.05 18 6.5 18M11.13 14M21.6 18.75L20.15 17.35Q20.58 17 20.79 16.54 21 16.08 21 15.5 21 14.45 20.27 13.73 19.55 13 18.5 13H17V11Q17 8.93 15.54 7.46 14.08 6 12 6 11.33 6 10.7 6.16 10.07 6.33 9.5 6.68L8.05 5.23Q8.93 4.63 9.91 4.31 10.9 4 12 4 14.93 4 16.96 6.04 19 8.07 19 11 20.73 11.2 21.86 12.5 23 13.78 23 15.5 23 16.5 22.63 17.31 22.25 18.15 21.6 18.75M14.83 12.03Z"}></ha-svg-icon
                ></span>
                <span class="rtext"
                  ><span class="rname">${s?"Linked to ProOS Connect":i?"Waiting for ProOS Connect":"Not linked"}</span
                  ><span class="rline">${e.name||""}${e.box_id?B` · ${e.box_id}`:K}${!s&&e.why?B` · ${e.why}`:K}</span></span
                >
                <span class="chip ${s?"green":"amber"}">${s?"Linked":"Not Linked"}</span>
              </div>
              ${r?B`<div class="row">
                    <span class="ricon ${"ended"===e.plan||"suspended"===e.plan?"red":"blue"}"
                      ><ha-svg-icon .path=${"M18 22H6V16L10 12L6 8V2H18V8L14 12L18 16M8 7.5L12 11.5L16 7.5V4H8M12 12.5L8 16.5V20H16V16.5M14 18H10V17.2L12 15.2L14 17.2Z"}></ha-svg-icon
                    ></span>
                    <span class="rtext"
                      ><span class="rname">${r}</span
                      ><span class="rline"
                        >${"trial"===e.plan&&n?`Ends ${n.toLocaleDateString(void 0,{day:"numeric",month:"long",year:"numeric"})} \xb7 ${l} ${1===l?"day":"days"} left`:"ended"===e.plan?"Remote access is closed. The home still works at home.":""}</span
                      ></span
                    >
                  </div>`:K}
            </div>
            <div class="head">Remote Access</div>
            <div class="list">
              <div class="row">
                <span class="ricon ${"open"===a?"green":"amber"}"><ha-svg-icon .path=${"M17.9,17.39C17.64,16.59 16.89,16 16,16H15V13A1,1 0 0,0 14,12H8V10H10A1,1 0 0,0 11,9V7H13A2,2 0 0,0 15,5V4.59C17.93,5.77 20,8.64 20,12C20,14.08 19.2,15.97 17.9,17.39M11,19.93C7.05,19.44 4,16.08 4,12C4,11.38 4.08,10.78 4.21,10.21L9,15V16A2,2 0 0,0 11,18M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2Z"}></ha-svg-icon></span>
                <span class="rtext"
                  ><span class="rname">${"open"===a?"On":s?"Connecting…":"Off"}</span
                  ><span class="rline wrap">${"open"===a&&o?o:s?"The line to ProOS Connect is opening.":"Opens once this home is linked."}</span></span
                >
                ${"open"===a&&o?B`<button class="btn small quiet" @click=${()=>this._copy(o)}>
                      <ha-svg-icon .path=${"M19,21H8V7H19M19,5H8A2,2 0 0,0 6,7V21A2,2 0 0,0 8,23H19A2,2 0 0,0 21,21V7A2,2 0 0,0 19,5M16,1H4A2,2 0 0,0 2,3V17H4V3H16V1Z"}></ha-svg-icon> ${this._copied?"Copied":"Copy"}
                    </button>`:K}
              </div>
            </div>
            <div class="foot">Read ${e.at?new Date(1e3*e.at).toLocaleTimeString():"—"} · refreshed every 20 seconds</div>`:K}
    </div>`}async _copy(t){try{await navigator.clipboard.writeText(t),this._copied=!0,window.setTimeout(()=>{this._copied=!1},2e3)}catch(t){}}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._copied=!1,this._first=!1}}t5.styles=[tA,d`
      .foot {
        margin-top: 14px;
        color: var(--secondary-text-color);
        font-size: 13px;
      }
      .btn ha-svg-icon {
        --mdc-icon-size: 16px;
        margin-inline-end: 4px;
      }
    `],t([tp({attribute:!1})],t5.prototype,"hass",void 0),t([tp({type:Boolean})],t5.prototype,"narrow",void 0),t([tu()],t5.prototype,"_r",void 0),t([tu()],t5.prototype,"_err",void 0),t([tu()],t5.prototype,"_copied",void 0),t5=t([tc("proos-connect")],t5);let t4=window.__proosKit["data/config_entries"],t3=window.__proosKit["data/device/device_registry"],t6=window.__proosKit["data/integration"],t8=window.__proosKit["util/brands-url"],t7=window.__proosKit["panels/config/devices/device-registry-detail/show-dialog-device-registry-detail"];class t9 extends tl{get _deviceId(){return decodeURIComponent(window.location.pathname.split("/proos-device/")[1]||"").replace(/\/.*$/,"")}willUpdate(){let t=this._deviceId;this.hass&&this._asked!==t&&this.hass.devices[t]&&(this._asked=t,this._load(t))}updated(){let t=this.hass?.devices[this._deviceId];t&&(document.title=`${t.name_by_user||t.name} – ProOS`)}async _load(t){let e=this.hass.devices[t],[s,i,a]=await Promise.all([(0,t4.getConfigEntries)(this.hass),this.hass.callWS({type:"config/entity_registry/list"}),this.hass.callWS({type:"history/history_during_period",start_time:new Date(Date.now()-1728e5).toISOString(),entity_ids:this._activityIds(t),minimal_response:!0,no_attributes:!0,significant_changes_only:!0}).catch(()=>({}))]),o=e.primary_config_entry||e.config_entries[0];this._entry=s.find(t=>t.entry_id===o),this._entry&&this.hass.loadBackendTranslation("title",[this._entry.domain]),this._disabled=i.filter(e=>e.device_id===t&&e.disabled_by).map(t=>({entity_id:t.entity_id,name:t.name||t.original_name||t.entity_id}));let r=t=>this._short(String(this.hass.states[t]?.attributes.friendly_name||t)),n=t=>t.charAt(0).toUpperCase()+t.slice(1).replace(/_/g," "),l=[];for(let[t,e]of Object.entries(a)){let s=[];for(let t=0;t<e.length;t++){let i=e[t],a=e[t+1],o=s[s.length-1];if("unavailable"===i.s&&a&&a.lu-i.lu<120&&o&&a.s===o.s){t++;continue}o&&o.s===i.s||s.push(i)}for(let e of s.slice(1))l.push({when:1e3*e.lu,name:r(t),state:n(e.s)})}l.sort((t,e)=>e.when-t.when),this._activity=l.slice(0,10)}_activityIds(t){let e=Object.values(this.hass.entities).filter(e=>e.device_id===t),s=e.filter(t=>!t.entity_category);return(s.length?s:e).map(t=>t.entity_id)}_short(t){let e=this.hass.devices[this._deviceId],s=e&&(e.name_by_user||e.name)||"";return s&&t.startsWith(s)&&t.length>s.length?t.slice(s.length).trim():t}_parts(){let t=this._deviceId;return Object.values(this.hass.entities).filter(e=>e.device_id===t&&this.hass.states[e.entity_id]).map(t=>{let e=this.hass.states[t.entity_id],s=t.entity_id.split(".")[0],i=t.entity_category?"diagnostic":["sensor","binary_sensor"].includes(s)?"sensors":"controls";return{id:t.entity_id,name:this._short(String(e.attributes.friendly_name||t.entity_id)),kind:s.replace("_"," "),state:this.hass.formatEntityState(e),on:["on","playing","open","home"].includes(e.state),group:i}}).sort((t,e)=>t.name.localeCompare(e.name))}render(){if(!this.hass)return K;let t=this.hass.devices[this._deviceId];if(!t)return B`<div class="page"><div class="top"><a class="pill" href="/config/devices/dashboard">‹ Devices</a></div><h1>Device not found</h1></div>`;let e=this._parts(),i=t=>e.filter(e=>e.group===t),a=e.length>0&&e.filter(t=>"diagnostic"!==t.group).every(t=>"unavailable"===this.hass.states[t.id].state),o=this._entry?.domain,r=o?(0,t6.domainToName)(this.hass.localize,o):"",n=t.area_id?this.hass.areas[t.area_id]?.name:void 0,l=(t,e)=>{let s=i(t);return s.length&&("all"===this._filter||this._filter===t)?B`<div class="card">
        <div class="chead"><span>${e}</span><span class="n">${s.length}</span></div>
        ${s.map(t=>B`<a class="part" href="#" @click=${e=>this._more(e,t.id)}>
            <span class="pt"><span class="pn">${t.name}</span><span class="pk">${t.kind}</span></span>
            <span class="chip ${t.on?"green":""}">${t.state}</span>
          </a>`)}
      </div>`:K},d=new Map;for(let t of this._activity){let e=new Date(t.when),s=new Date,i=new Date(Date.now()-864e5),a=e.toDateString()===s.toDateString()?"Today":e.toDateString()===i.toDateString()?"Yesterday":e.toLocaleDateString([],{weekday:"long"});d.set(a,[...d.get(a)||[],t])}return B`<div class="page">
      <div class="top">
        ${o?B`<a class="pill" href=${`/config/integrations/integration/${o}`}>‹ ${r}</a>`:B`<a class="pill" href="/config/devices/dashboard">‹ Devices</a>`}
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <h1>${t.name_by_user||t.name}</h1>
      <div class="info">
        ${o?B`<span class="logo"><img alt="" src=${(0,t8.brandsUrl)({domain:o,type:"icon",darkOptimized:!0},this.hass.auth.data.hassUrl)} crossorigin="anonymous" referrerpolicy="no-referrer" /></span>`:K}
        <span class="who"><span class="mk">${[t.manufacturer,t.model].filter(Boolean).join(" ")}</span><span class="it">${r}${n?` \xb7 ${n}`:""}</span></span>
        ${t.sw_version?B`<span class="fw"><span class="fl">Firmware</span><span class="fv">${t.sw_version}</span></span>`:K}
        <span class="grow"></span>
        <span class="chip ${a?"red":"green"}">${a?"Unavailable":"Connected"}</span>
        <button class="btn quiet small" @click=${this._editDevice}>${n?"Move Room":"Add to Room"}</button>
        <button class="btn quiet small" @click=${this._editDevice}>Rename</button>
        <button class="btn quiet small" @click=${()=>(0,tk.navigate)(`/config/devices/device/${t.id}`)}>Full Details</button>
      </div>
      <div class="filters">
        ${[["all","All",e.length],["controls","Controls",i("controls").length],["sensors","Sensors",i("sensors").length],["diagnostic","Diagnostic",i("diagnostic").length],["off","Off",this._disabled.length]].map(([t,e,s])=>B`<button class="f ${this._filter===t?"on":""}" @click=${()=>this._filter=t}>${e}${"all"===t?K:B` <span>${s}</span>`}</button>`)}
      </div>
      <div class="cols">
        <div>
          ${l("controls","Controls")} ${l("sensors","Sensors")} ${l("diagnostic","Diagnostic")}
          ${"off"===this._filter?B`<div class="card">
                <div class="chead"><span>Off</span><span class="n">${this._disabled.length}</span></div>
                ${this._disabled.length?this._disabled.map(t=>B`<div class="part"><span class="pt"><span class="pn">${this._short(t.name)}</span><span class="pk">turned off</span></span></div>`):B`<div class="empty">Nothing is turned off.</div>`}
              </div>`:K}
        </div>
        <div>
          <div class="card">
            <div class="chead"><span>Activity</span><span class="live">● LIVE</span></div>
            ${this._activity.length?[...d.entries()].map(([t,e])=>B`<div class="day">${t}</div>
                    ${e.map(t=>B`<div class="act">
                        <span class="pt"><span class="pn">${t.name}</span><span class="pk">${new Date(t.when).toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"})}</span></span>
                        <span class="as">${t.state}</span>
                      </div>`)}`):B`<div class="empty">Nothing in the last two days.</div>`}
          </div>
          <a class="card link" href=${`/config/devices/device/${t.id}`}>
            <span class="pt"><span class="pn">Full Details</span><span class="pk plain">Every setting for this device</span></span>
            <ha-svg-icon class="chev" .path=${s}></ha-svg-icon>
          </a>
        </div>
      </div>
    </div>`}_more(t,e){t.preventDefault(),(0,tQ.fireEvent)(this,"hass-more-info",{entityId:e})}_editDevice(){let t=this.hass.devices[this._deviceId];t&&(0,t7.showDeviceRegistryDetailDialog)(this,{device:t,updateEntry:async e=>{await (0,t3.updateDeviceRegistryEntry)(this.hass.callWS,t.id,e)}})}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._filter="all",this._disabled=[],this._activity=[],this._asked=""}}t9.styles=[tA,d`
      h1 {
        margin: 14px 0 14px;
      }
      .info {
        display: flex;
        align-items: center;
        gap: 14px;
        background: var(--card-background-color);
        border-radius: 18px;
        padding: 16px;
        margin-bottom: 16px;
        flex-wrap: wrap;
      }
      .logo {
        width: 48px;
        height: 48px;
        border-radius: 12px;
        background: #23252c;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      .logo img {
        width: 30px;
        height: 30px;
        object-fit: contain;
      }
      .who,
      .fw,
      .pt {
        display: flex;
        flex-direction: column;
        min-width: 0;
      }
      .mk {
        font-size: 17px;
        font-weight: 700;
      }
      .it,
      .fl,
      .pk {
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .fv {
        font-size: 15px;
        font-weight: 600;
      }
      .grow {
        flex: 1;
      }
      .filters {
        display: flex;
        gap: 8px;
        margin-bottom: 16px;
        flex-wrap: wrap;
      }
      .f {
        padding: 8px 14px;
        border-radius: 10px;
        border: 0;
        background: #1c1d22;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 14px;
        font-weight: 600;
        cursor: pointer;
      }
      .f span {
        color: var(--secondary-text-color);
        font-weight: 400;
      }
      .f.on {
        background: #fff;
        color: #000;
      }
      .f.on span {
        color: #555;
      }
      .card {
        display: block;
        background: var(--card-background-color);
        border-radius: 18px;
        padding: 14px 16px;
        margin-bottom: 14px;
      }
      .card.link {
        display: flex;
        align-items: center;
        justify-content: space-between;
      }
      .chead {
        display: flex;
        justify-content: space-between;
        font-size: 17px;
        font-weight: 700;
        margin-bottom: 8px;
      }
      .chead .n {
        color: var(--secondary-text-color);
        font-weight: 400;
      }
      .live {
        color: #6fe3a0;
        font-size: 12px;
        font-weight: 700;
      }
      .part,
      .act {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding: 9px 0;
        border-top: 1px solid #23242a;
      }
      .pn {
        font-size: 15px;
        font-weight: 600;
      }
      .pk {
        text-transform: capitalize;
      }
      .pk.plain {
        text-transform: none;
      }
      .as {
        font-size: 14px;
        color: var(--secondary-text-color);
      }
      .day {
        margin-top: 6px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }
    `],t([tp({attribute:!1})],t9.prototype,"hass",void 0),t([tp({type:Boolean})],t9.prototype,"narrow",void 0),t([tu()],t9.prototype,"_filter",void 0),t([tu()],t9.prototype,"_entry",void 0),t([tu()],t9.prototype,"_disabled",void 0),t([tu()],t9.prototype,"_activity",void 0),t9=t([tc("proos-device")],t9);class et extends tl{updated(){document.title="ProOS Help – ProOS"}render(){if(!this.hass)return K;let t=(new URLSearchParams(window.location.search).get("topic")||"").replace(/^\/(docs|integrations)\//,"").replace(/[#?].*$/,"").replace(/[/_-]+/g," ").trim();return B`<div class="page">
      <div class="top"><a class="pill" href="#" @click=${this._back}>‹ Back</a></div>
      <div class="titlerow">
        <div>
          <h1>ProOS Help</h1>
          ${t?B`<div class="sub">Topic: ${t}</div>`:K}
        </div>
      </div>
      <div class="card">
        <p>Ask Assist about this. It knows this system and can explain or check it for you.</p>
        <button @click=${this._assist}>Ask Assist</button>
        <p class="small">For anything else, contact your ProOS installer.</p>
      </div>
    </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}_back(t){t.preventDefault(),history.back()}constructor(...t){super(...t),this.narrow=!1}}et.styles=[tA,d`
    :host {
      display: block;
      height: 100%;
      overflow-y: auto;
      background: var(--primary-background-color);
      color: var(--primary-text-color);
    }
    .page {
      max-width: 760px;
    }
    .sub {
      color: var(--secondary-text-color);
      text-transform: capitalize;
    }
    .card {
      background: var(--card-background-color);
      border-radius: 18px;
      padding: 20px;
      font-size: 16px;
    }
    button {
      padding: 11px 18px;
      border-radius: 12px;
      border: 0;
      background: #2139f0;
      color: #fff;
      font: inherit;
      font-weight: 600;
      cursor: pointer;
    }
    .small {
      color: var(--secondary-text-color);
      font-size: 14px;
    }
    .back {
      display: inline-block;
      margin-top: 18px;
      padding: 9px 18px;
      border-radius: 22px;
      background: #1c1d22;
      color: #fff;
      text-decoration: none;
      font-weight: 600;
    }
  `],t([tp({attribute:!1})],et.prototype,"hass",void 0),t([tp({type:Boolean})],et.prototype,"narrow",void 0),et=t([tc("proos-help")],et);let ee=window.__proosKit["data/image_upload"],es=async(t,e,s)=>{let i=await t.fetchWithAuth(`/api/proos/${e}`,{method:void 0===s?"GET":"POST",headers:{"Content-Type":"application/json"},body:void 0===s?void 0:JSON.stringify(s)}),a={};try{a=await i.json()}catch(t){a={}}if(!i.ok)throw Error(a.error||`ProOS answered ${i.status}`);return a};class ei extends tl{updated(t){this.instant&&t.has("_staged")&&this._staged&&!this._busy&&this._save();let e=`${this.kind}|${this.name}`;this.hass&&e!==this._openedFor&&(this._openedFor=e,this._opening())}get _shown(){return this._staged?this._staged.url:this.value||this._fallback}render(){let t=this._shown;return B`
      <div class="lbl">Background</div>
      <div
        class="prev ${t?"has":""}"
        style=${t?`background-image:url('${t}')`:""}
      >
        ${t?K:B`<span class="none">No image</span>`}
        ${this._making?B`<div class="making">Creating your picture…</div>`:K}
      </div>
      <div class="gen">
        <input
          .value=${this._words}
          placeholder="Describe or search anything — e.g. Aston Martin at night, misty forest"
          autocomplete="off"
          @keydown=${t=>{"Enter"===t.key&&this._find()}}
          @input=${t=>{this._words=t.target.value}}
        />
        <button
          class="find"
          ?disabled=${this._finding}
          @click=${this._find}
        >
          ${this._finding?"Finding…":"Find"}
        </button>
      </div>
      <div class="note">${this._note}</div>
      <div class="acts">
        <button class="own" @click=${this._useMyOwn}>Use My Own</button>
        <button
          class="rm"
          style=${(this._staged?this._staged.url:this.value)?"":"visibility:hidden"}
          @click=${this._remove}
        >
          Remove
        </button>
        <span class="or">or pick a style below</span>
      </div>
      <div class="row">
        ${this._tiles.map(t=>B`<button
              class="tile ${t.made?"made":""}"
              style="background-image:url('${t.thumb}')"
              @click=${()=>this._pick(t)}
            >
              ${t.label?B`<span>${t.label}</span>`:K}
            </button>`)}
      </div>
      <div class="save" style=${this.instant?"display:none":""}>
        <button
          class="p"
          ?disabled=${this._busy||!this._staged}
          @click=${this._save}
        >
          ${this._busy?"Saving…":"Save"}
        </button>
        <button ?disabled=${!this._staged} @click=${this._cancel}>Cancel</button>
      </div>
    `}async _opening(){try{let t="scene"===this.kind?"scenes/art/styles":"rooms/art/styles",e=await es(this.hass,`${t}?name=${encodeURIComponent(this.name||"")}`);if(this._tiles=this._openingTiles(e),"scene"===this.kind)this._fallback=e.styles&&e.styles[0]||null;else if("area"===this.kind)try{let t=await es(this.hass,"rooms/photos"),e=String(this.name||"").toLowerCase().replace(/[^a-z0-9 ]+/g," "),s=null;for(let i of t.catalog||[])for(let t of i.keywords||[])!s&&t&&e.includes(t)&&(s=i.url);this._fallback=s||t.default||null}catch(t){this._fallback=null}!1===e.can_generate&&(this._note="No image key set — Find will show pictures and a matched style.")}catch(t){this._tiles=[],this._note="Core did not answer."}}_openingTiles(t){let e=(Array.isArray(t&&t.in_use)?t.in_use:[]).filter(t=>t&&t.url).slice(0,12),s={};e.forEach(t=>{s[String(t.url).split("?")[0]]=1});let i=(t&&t.styles||[]).filter(t=>!s[String(t).split("?")[0]]);return[...e.map(t=>{let e;return{thumb:String((e=t.thumb||t.url)||"").startsWith("/photo/")?`/api/proos${e}`:String(e||""),url:t.url}}),...i.map(t=>({thumb:t,url:t}))]}async _find(){let t=this._words.trim();if(!t){this._note="Type what you are looking for first — anything: a room, a view, a car.";return}let e=++this._tok;this._picked=!1,this._make(t,e),this._finding=!0;try{let s=await es(this.hass,`photos/search?q=${encodeURIComponent(t)}`);if(e!==this._tok)return;let i=this._tiles.filter(t=>t.made),a=(s.photos||[]).map(t=>({thumb:t.thumb||t.url,url:t.url})),o=this._openingTiles({in_use:s.in_use||[],styles:[]}),r={};this._tiles=[...i,...a,...o].filter(t=>{let e=String(t.url).split("?")[0];return!r[e]&&(r[e]=1,!0)}),i.length||(this._note=a.length?"Tap one, then Save — or wait for the picture being created for you.":"Your picture is being created.")}catch(t){this._note=t.message}this._finding=!1}async _make(t,e){this._making=!0;try{let s,i=await es(this.hass,"scene"===this.kind?"scenes/art":"rooms/art",{name:this.name||t,describe:t});if(e!==this._tok)return;let a=null;if(i.b64){let t=atob(i.b64),e=new Uint8Array(t.length);for(let s=0;s<t.length;s++)e[s]=t.charCodeAt(s);s=new Blob([e],{type:"image/png"});let o=URL.createObjectURL(s);a={thumb:o,url:o,made:!0,label:"Created for You"}}else i.url&&(a={thumb:i.url,url:i.url,made:!0,label:"Matched Style"});if(!a){this._note="Couldn't create a picture this time — pick one below, or try other words.";return}a.blob=s,this._tiles=[a,...this._tiles.filter(t=>!t.made)],this._picked||(this._staged={url:a.url,blob:s},this._note=i.b64?"Created for you — press Save to apply it.":"No image key — applied a matched style. Press Save to keep it.")}catch(t){e===this._tok&&(this._note="Couldn't create a picture this time — pick one below, or try other words.")}finally{e===this._tok&&(this._making=!1)}}_pick(t){this._picked=!0,this._staged={url:t.url,blob:t.blob},this._note=t.made?"Created for you — press Save to apply it.":"Press Save to keep it."}_useMyOwn(){let t=document.createElement("input");t.type="file",t.accept="image/*",t.onchange=()=>{let e=t.files?.[0];e&&(this._picked=!0,this._staged={url:URL.createObjectURL(e),blob:e},this._note="Your own picture — press Save to keep it.")},t.click()}_remove(){this._picked=!0,this._staged={url:null},this._note="Press Save to remove the picture."}_cancel(){this._staged=null,this._note=""}async _save(){let t=this._staged;if(t){this._busy=!0;try{let e=null;if(t.url){let s=t.blob||await (await fetch(t.url)).blob(),i=new File([s],`${this.name||this.kind}.jpg`,{type:s.type||"image/jpeg"}),a=await (0,ee.createImage)(this.hass.fetchWithAuth,this.hass.localize,i);e=`${ee.URL_PREFIX}${a.id}/original`}this.value=e,this._staged=null,this._note=this.instant?e?"Press Save to keep it.":"Press Save to remove the picture.":e?"Saved.":"Picture removed.",(0,tQ.fireEvent)(this,"change"),(0,tQ.fireEvent)(this,"value-changed",{value:e})}catch(t){this._note=`Couldn't keep that picture: ${t.message}`}this._busy=!1}}constructor(...t){super(...t),this.kind="area",this.name="",this.value=null,this.instant=!1,this._fallback=null,this._staged=null,this._words="",this._tiles=[],this._making=!1,this._finding=!1,this._note="",this._busy=!1,this._tok=0,this._picked=!1,this._openedFor=""}}ei.styles=d`
    :host {
      display: block;
    }
    .lbl {
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #8c909b;
      margin: 0 0 8px;
    }
    .prev {
      position: relative;
      height: 150px;
      border-radius: 12px;
      background: #1a1b21 center / cover no-repeat;
      border: 1px solid rgba(255, 255, 255, 0.08);
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }
    .none {
      color: #8c909b;
      font-size: 13px;
    }
    /* 1.0's .ps-making: the whole preview says it is coming */
    .making {
      position: absolute;
      inset: 0;
      display: grid;
      place-items: center;
      background: rgba(0, 0, 0, 0.55);
      color: #fff;
      font-size: 13px;
      font-weight: 600;
      border-radius: inherit;
      animation: psPulse 1.4s ease-in-out infinite;
    }
    @keyframes psPulse {
      0%,
      100% {
        opacity: 1;
      }
      50% {
        opacity: 0.6;
      }
    }
    .gen {
      display: flex;
      gap: 8px;
      margin-top: 16px;
    }
    input {
      flex: 1;
      min-width: 0;
      box-sizing: border-box;
      background: #1a1b21;
      border: 1px solid #2a2c33;
      border-radius: 12px;
      height: 48px;
      padding: 0 14px;
      color: #fff;
      font: 14px inherit;
      font-family: inherit;
    }
    button {
      border: 0;
      border-radius: 12px;
      padding: 0 16px;
      height: 44px;
      font: 600 14px inherit;
      font-family: inherit;
      background: #1a1b21;
      color: #fff;
      cursor: pointer;
    }
    button.find,
    button.p {
      background: #4d63ff;
      height: 48px;
      padding: 0 20px;
    }
    button[disabled] {
      opacity: 0.6;
    }
    /* 1.0's .ra-note: its line is always there, so nothing below it moves */
    .note {
      color: #8c909b;
      font-size: 12px;
      margin-top: 7px;
      min-height: 17px;
      line-height: 1.4;
    }
    .acts {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 14px;
    }
    button.own {
      flex: 1;
      border: 1px dashed rgba(255, 255, 255, 0.18);
      background: #1e1f25;
    }
    button.rm {
      background: transparent;
      color: #ff8a70;
    }
    .or {
      color: #8c909b;
      font-size: 12px;
      white-space: nowrap;
    }
    /* 1.0's .ra-styles / .ra-style: three across, 16:10 */
    .row {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 7px;
      margin-top: 10px;
      min-height: 60px;
    }
    .tile {
      position: relative;
      width: 100%;
      aspect-ratio: 16 / 10;
      padding: 0;
      border-radius: 10px;
      background: #1a1b21 center / cover no-repeat;
      border: 1px solid rgba(255, 255, 255, 0.08);
    }
    .tile.made {
      outline: 2px solid #4d63ff;
    }
    .tile span {
      position: absolute;
      left: 6px;
      bottom: 6px;
      font-size: 11px;
      font-weight: 700;
      color: #fff;
      text-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
    }
    .save {
      display: flex;
      gap: 8px;
      margin-top: 16px;
    }
    .save button {
      flex: 1;
    }
  `,t([tp({attribute:!1})],ei.prototype,"hass",void 0),t([tp()],ei.prototype,"kind",void 0),t([tp()],ei.prototype,"name",void 0),t([tp()],ei.prototype,"value",void 0),t([tp({type:Boolean})],ei.prototype,"instant",void 0),t([tu()],ei.prototype,"_fallback",void 0),t([tu()],ei.prototype,"_staged",void 0),t([tu()],ei.prototype,"_words",void 0),t([tu()],ei.prototype,"_tiles",void 0),t([tu()],ei.prototype,"_making",void 0),t([tu()],ei.prototype,"_finding",void 0),t([tu()],ei.prototype,"_note",void 0),t([tu()],ei.prototype,"_busy",void 0),ei=t([tc("proos-picture-field")],ei);let ea={instant:["green","Instant"],plan:["blue","Instant · Plan"],ai:["amber","Sent to the AI"],live:["blue","Talk Live"],"not recorded":["","Not Recorded"]};class eo extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="Heard – ProOS"}async _load(){try{let t=await this.hass.fetchWithAuth("/api/proos/assist/heard",{cache:"no-store"}),e=await t.json().catch(()=>({}));this._d=t.ok?e:{error:403===t.status?"Heard is for installer accounts.":`ProOS Core answered ${t.status}`}}catch(t){this._d={error:"ProOS Core couldn't be read."}}}render(){if(!this.hass)return K;let t=this._d,e=(0,tP.proSectionTabs)(window.location.pathname),s=t&&t.heard||[];return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Heard</h1>
          <div class="sub">Every sentence said to Assist today, and how it was understood</div>
        </div>
      </div>
      ${e&&e.length?B`<div class="tabs">${e.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      <div class="list">
        ${!t?B`<div class="empty">Reading…</div>`:t.error?B`<div class="empty">${t.error}</div>`:!s.length?B`<div class="empty">Nothing has been said to Assist today.</div>`:s.map(t=>this._row(t))}
      </div>
    </div>`}_row(t){let e=t.how||{},s=ea[e.road]||["",e.road||"?"],i=[e.matched,(e.tools||[]).join(", ")].filter(Boolean).join(" · ");return B`<div class="row heard">
      <span class="when">${t.when||""}</span>
      <span class="rtext">
        <span class="rname wrap">“${t.said||""}”</span>
        <span class="rline wrap">${[t.reply,t.where,t.who].filter(Boolean).join(" · ")}</span>
        ${i?B`<span class="rline wrap dim">${i}</span>`:K}
      </span>
      <span class="chip ${s[0]}">${s[1]}</span>
    </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._d=null,this._first=!1}}eo.styles=[tA,d`
      .row.heard {
        align-items: flex-start;
      }
      .when {
        width: 64px;
        flex: none;
        padding-top: 2px;
        font-size: 13px;
        color: rgba(255, 255, 255, 0.36);
        font-variant-numeric: tabular-nums;
      }
      .wrap {
        white-space: normal;
      }
      .dim {
        color: rgba(255, 255, 255, 0.36);
      }
    `],t([tp({attribute:!1})],eo.prototype,"hass",void 0),t([tp({type:Boolean})],eo.prototype,"narrow",void 0),t([tu()],eo.prototype,"_d",void 0),eo=t([tc("proos-heard")],eo);let er=t=>{if(!t)return"—";try{return new Date(1e3*t).toLocaleDateString(void 0,{day:"numeric",month:"short",year:"numeric"})}catch(t){return"—"}};class en extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="Credentials – ProOS"}async _load(){try{let t=await this.hass.fetchWithAuth("/api/proos/credentials",{cache:"no-store"});if(!t.ok)throw Error(`HTTP ${t.status}`);let e=await t.json();this._services=e&&e.services||[],this._err=""}catch(t){this._err="Couldn't reach ProOS Core"}}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname),e=(this._services||[]).filter(t=>t.set||"music_assistant"===t.service);return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Credentials</h1>
          <div class="sub">Service logins ProOS keeps — what each is for, never its value</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._err?B`<div class="list"><div class="empty">${this._err}</div></div>`:!this._services?B`<div class="list"><div class="empty">Reading credentials…</div></div>`:B`${e.length?e.map(t=>this._card(t)):B`<div class="list"><div class="empty">No service tokens yet — connect Music, or add a token below.</div></div>`}
              ${this._msg?B`<div class="msg">${this._msg}</div>`:K}
              ${this._form?this._renderForm():B`<button class="btn quiet add" @click=${()=>this._open("","")}>+ Add a Service Token</button>`}`}
    </div>`}_card(t){let e,s=!!t.set,i="music"===t.managed_by||"music_assistant"===t.service;return B`<div class="card">
      <div class="ctop">
        <span class="dot ${s?"on":""}"></span>
        <span class="cname">${t.name||t.service}</span>
        <span class="chip ${s?"green":""}">${s?"Active":"Not Set"}</span>
      </div>
      <div class="meta">
        <div>Type <b>${({long_lived:"Access token",ha_discovery:"Auto-discovery"})[(e=t.kind)||""]||(e?String(e).replace(/_/g," "):"—")}</b></div>
        ${t.host?B`<div>Host <code>${t.host}${t.port?":"+t.port:""}</code></div>`:K}
        <div>Token <code>${t.last4?"••••"+t.last4:"—"}</code></div>
        ${t.created?B`<div>Added ${er(t.created)}${t.rotated?" · rotated "+er(t.rotated):""}</div>`:K}
      </div>
      ${i?B`<div class="managed">Managed in Music</div>`:B`<div class="actions">
            <button class="btn quiet small" @click=${()=>this._open(t.service,t.name||t.service)}>Rotate</button>
            <button class="btn quiet small revoke" @click=${()=>this._revoke(t.service)}>
              ${this._arm===t.service?"Tap again to revoke":"Revoke"}
            </button>
          </div>`}
    </div>`}_renderForm(){let t=!!this._form.svc;return B`<div class="card form">
      <label>Service Key<input id="svc" .value=${this._form.svc} ?disabled=${t} placeholder="e.g. spotify" /></label>
      ${t?K:B`<div class="hint">Lowercase id ProOS uses internally.</div>`}
      ${t?K:B`<label>Display Name<input id="nm" placeholder="e.g. Spotify" /></label>`}
      <label>${t?"New Token":"Token"}<input id="tok" placeholder="Paste the API token" /></label>
      <div class="actions">
        <button class="btn" @click=${this._save}>${t?"Rotate Token":"Save Token"}</button>
        <button class="btn quiet" @click=${()=>this._form=void 0}>Cancel</button>
      </div>
    </div>`}_open(t,e){this._msg="",this._form={svc:t,name:e}}_val(t){return(this.renderRoot.querySelector("#"+t)?.value||"").trim()}async _save(){let t=this._form?.svc||"",e=(t||this._val("svc")).toLowerCase().replace(/[^a-z0-9_]/g,"_"),s=t?"":this._val("nm"),i=this._val("tok");if(!e){this._msg="Enter a service key";return}if("music_assistant"===e){this._msg="Manage Music in the Music section";return}if(!i){this._msg="Paste a token";return}let a={token:i};s&&(a.name=s);try{let s=await this.hass.fetchWithAuth("/api/proos/credentials/"+encodeURIComponent(e),{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(a)}),i=await s.json().catch(()=>({}));if(!s.ok){this._msg=i.error||"Save failed";return}this._msg=t?"Rotated":"Token stored",this._form=void 0,this._load()}catch(t){this._msg="ProOS Core couldn't be reached"}}async _revoke(t){if(this._arm!==t){this._arm=t;return}this._arm="";try{let e=await this.hass.fetchWithAuth("/api/proos/credentials/"+encodeURIComponent(t),{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({clear:!0})}),s=await e.json().catch(()=>({}));this._msg=e.ok?"Revoked":s.error||"Revoke failed",this._load()}catch(t){this._msg="ProOS Core couldn't be reached"}}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._err="",this._arm="",this._msg="",this._first=!1}}en.styles=[tA,d`
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .ctop {
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .cname {
        flex: 1;
        font-size: 15px;
      }
      .dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.25);
      }
      .dot.on {
        background: #34c759;
      }
      .meta {
        margin-top: 8px;
        display: grid;
        gap: 4px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .meta b {
        color: var(--primary-text-color);
        font-weight: 400;
      }
      .actions {
        margin-top: 10px;
        display: flex;
        gap: 8px;
      }
      .revoke {
        color: #ff6b6b;
      }
      .managed {
        margin-top: 10px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .add {
        margin-top: 14px;
      }
      .msg {
        margin-top: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .form label {
        display: grid;
        gap: 6px;
        margin-top: 10px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }
      .form input {
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 14px;
      }
      .hint {
        margin-top: 4px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }
    `],t([tp({attribute:!1})],en.prototype,"hass",void 0),t([tp({type:Boolean})],en.prototype,"narrow",void 0),t([tu()],en.prototype,"_services",void 0),t([tu()],en.prototype,"_err",void 0),t([tu()],en.prototype,"_form",void 0),t([tu()],en.prototype,"_arm",void 0),t([tu()],en.prototype,"_msg",void 0),en=t([tc("proos-credentials")],en);class el extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._loadConnect(),this._loadRows())}updated(){document.title="Test Alerts – ProOS"}_phones(){return Object.keys((this.hass.services||{}).notify||{}).filter(t=>0===t.indexOf("mobile_app_")).sort()}async _loadConnect(){try{let t=await this.hass.fetchWithAuth("/api/proos/assist/connect",{cache:"no-store"});this._cx=t.ok?await t.json():null}catch(t){this._cx=null}}async _loadRows(){this._rows=void 0;try{let t=await this.hass.fetchWithAuth("/api/proos/push/signins",{cache:"no-store"});if(403===t.status){this._rows=null,this._rowsNote="The sign-ins on this box are shown to Tech accounts.";return}this._rows=t.ok?(await t.json()||{}).signins||[]:null,this._rowsNote=t.ok?"":"The sign-ins on this box couldn’t be read."}catch(t){this._rows=null,this._rowsNote="The sign-ins on this box couldn’t be read."}}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname),e=this._cx,s=!!(e&&e.ready&&e.ready.push);return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Test Alerts</h1>
          <div class="sub">
            ${void 0===e?"Reading ProOS Connect…":null===e?B`<span class="warn">ProOS Connect couldn’t be read</span>`:s?B`<span class="ok">Included in ProOS Connect · Active</span>`:B`<span class="warn">ProOS Connect doesn’t hold the Apple push key yet</span> — alerts can’t reach phones until it does.`}
          </div>
        </div>
        <button class="btn" ?disabled=${this._sending} @click=${this._send}>${this._sending?"Sending…":"Send Test Alert"}</button>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._msg?B`<div class="msg">${this._msg}</div>`:K}
      <div class="list">
        ${void 0===this._rows?B`<div class="empty">Reading the phones this box knows…</div>`:null===this._rows?B`<div class="empty">${this._rowsNote}</div>`:!this._rows.length?B`<div class="empty">No apps are signed in to this box yet — sign in on a ProOS phone first.</div>`:this._rows.map(t=>this._row(t))}
      </div>
    </div>`}_row(t){let e,s=[];s.push(t.heard?"Last heard from the app · "+(isNaN((e=new Date(t.heard)).getTime())?"":e.toLocaleString()):"Not heard from since the box last started"),t.shares>0&&s.push(B`<span class="warn"
          >Shares the name “${t.name}” with ${t.shares} other sign-in${t.shares>1?"s":""} — the box sends alerts by name, so
          only one of them gets alerts for “${t.name}”</span
        >`);let i=t.last_alert;if(i){let e=i.receipt||{},a=e["apns-unique-id"],o=e["apns-id"];s.push((i.ok?`The last alert for “${t.name}” went here \xb7 Apple accepted it`:`The last alert for “${t.name}” went here \xb7 did not get through: ${i.words||""}`)+(i.at?" · "+new Date(1e3*i.at).toLocaleString():"")),i.ok&&(a||o)&&s.push(B`<span class="sel">Apple Receipt · ${a||o}</span>${a?"":" (live server)"}`)}return B`<div class="row signin">
      <span class="rtext">
        <span class="rname wrap">${t.name} <span class="dim">· ${t.app}${t.model?" · "+t.model:""}${t.os?" · "+t.os:""}</span></span>
        ${s.map(t=>B`<span class="rline wrap">${t}</span>`)}
      </span>
      <button class="btn quiet small" @click=${()=>this._remove(t.entry_id)}>
        ${this._sure===t.entry_id?"Tap Again to Remove":"Remove"}
      </button>
    </div>`}async _send(){let t=this._phones();if(!t.length){this._msg="No phones to send to";return}this._sending=!0;let e=await Promise.all(t.map(t=>this.hass.callService("notify",t,{title:"ProOS",message:"Test alert from your home — notifications are working."}).then(()=>!0,()=>!1)));this._msg=e.every(Boolean)?"Sent to every phone":"Sent — some phones could not be reached; see below",this._sending=!1,setTimeout(()=>this._loadRows(),6e3)}async _remove(t){if(this._sure!==t){this._sure=t,setTimeout(()=>{this._sure===t&&(this._sure="")},5e3);return}this._sure="";try{let e=await this.hass.fetchWithAuth("/api/proos/push/signins/remove",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({entry_id:t})});this._msg=e.ok?"Sign-in removed":"The box couldn’t remove it"}catch(t){this._msg="The box couldn’t remove it"}this._loadRows()}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._rowsNote="",this._sending=!1,this._msg="",this._sure="",this._first=!1}}el.styles=[tA,d`
      .ok {
        color: #84d9b4;
      }
      .warn {
        color: #e3a23c;
      }
      .msg {
        margin-top: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .row.signin {
        align-items: flex-start;
      }
      .wrap {
        white-space: normal;
      }
      .dim {
        color: var(--secondary-text-color);
        font-size: 13px;
      }
      .sel {
        user-select: all;
      }
    `],t([tp({attribute:!1})],el.prototype,"hass",void 0),t([tp({type:Boolean})],el.prototype,"narrow",void 0),t([tu()],el.prototype,"_cx",void 0),t([tu()],el.prototype,"_rows",void 0),t([tu()],el.prototype,"_rowsNote",void 0),t([tu()],el.prototype,"_sending",void 0),t([tu()],el.prototype,"_msg",void 0),t([tu()],el.prototype,"_sure",void 0),el=t([tc("proos-alerts")],el);let ed=window.__proosKit["dialogs/generic/show-dialog-box"];class ec extends tl{updated(){document.title="Reset – ProOS"}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname);return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Reset</h1>
          <div class="sub">A recovery backup is taken before anything is changed</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._msg?B`<div class="msg">${this._msg}</div>`:K}
      <div class="list">
        <div class="row">
          <span class="rtext">
            <span class="rname">Reset Project</span>
            <span class="rline wrap"
              >Clears this home's rooms, devices, integrations, automations, scenes and dashboards. Sign-ins, people, the home's
              name and ProOS Connect stay.</span
            >
          </span>
          <button class="btn quiet" ?disabled=${!!this._busy} @click=${this._project}>
            ${"project"===this._busy?"Resetting…":"Reset Project"}
          </button>
        </div>
        <div class="row">
          <span class="rtext">
            <span class="rname">Factory Reset</span>
            <span class="rline wrap"
              >Takes the box back to how it shipped. Everything is cleared, including every sign-in and the home's name; the box
              is then found as a New ProOS Box and set up again.</span
            >
          </span>
          <button class="btn danger" ?disabled=${!!this._busy} @click=${this._factory}>
            ${"factory"===this._busy?"Resetting…":"Factory Reset"}
          </button>
        </div>
      </div>
    </div>`}async _project(){await (0,ed.showConfirmationDialog)(this,{title:"Reset Project?",text:"This home's rooms, devices, integrations, automations, scenes and dashboards will be cleared. Sign-ins, people, the home's name and ProOS Connect stay. A recovery backup is taken first. The box restarts while it resets.",confirmText:"Reset Project",dismissText:"Cancel",destructive:!0})&&this._run("project","/api/proos/reset","RESET")}async _factory(){await (0,ed.showConfirmationDialog)(this,{title:"Factory Reset This Box?",text:"Everything on this box will be cleared, including every sign-in and the home's name. The box will be found as a New ProOS Box and set up again. A recovery backup is taken first. The box restarts while it resets.",confirmText:"Factory Reset",dismissText:"Cancel",destructive:!0})&&this._run("factory","/api/proos/factory-reset","FACTORY")}async _run(t,e,s){this._busy=t,this._msg="";try{let t=await this.hass.fetchWithAuth(e,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({confirm:s})});if(t.ok){this._msg="Resetting — the box restarts and comes back in a few minutes";return}let i=await t.json().catch(()=>({}));this._msg="The box didn’t reset: "+(i.error||t.status)}catch(t){this._msg="The box couldn’t be reached"}this._busy=""}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._busy="",this._msg=""}}ec.styles=[tA,d`
      .msg {
        margin-top: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .wrap {
        white-space: normal;
      }
      .row {
        align-items: flex-start;
        gap: 16px;
      }
      .btn.danger {
        background: var(--error-color, #db4437);
        color: #fff;
        border-color: transparent;
      }
    `],t([tp({attribute:!1})],ec.prototype,"hass",void 0),t([tp({type:Boolean})],ec.prototype,"narrow",void 0),t([tu()],ec.prototype,"_busy",void 0),t([tu()],ec.prototype,"_msg",void 0),ec=t([tc("proos-reset")],ec);class eh extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="Handover Checklist – ProOS"}async _load(){try{let t=await this.hass.fetchWithAuth("/api/proos/project/prepare",{cache:"no-store"});if(403===t.status){this._err="The handover checklist is shown to Tech accounts.";return}this._d=t.ok?await t.json():null,t.ok||(this._err="ProOS Core couldn't be read.")}catch(t){this._err="ProOS Core couldn't be read."}}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname),e=this._d?(t=>{if(!t||!Array.isArray(t.rooms))return null;let e=0,s=0;return{rooms:t.rooms.map(t=>{let i=(t.checks||[]).map(t=>({label:t.label,state:!0===t.ok?"ok":!1===t.ok?"fail":"unknown",fix:t.fix||void 0,note:t.note||void 0,via:t.via||void 0})),a=i.filter(t=>"fail"===t.state).length,o=i.filter(t=>"unknown"===t.state).length;return e+=a,s+=o,{area:t.area||"",display:t.display||null,rows:i,fails:a,unknowns:o,empty:0===i.length}}),totalFails:e,totalUnknowns:s}})(this._d):null,s=e?(e.totalFails?`${e.totalFails} issue${1===e.totalFails?"":"s"}`:"No issues")+(e.totalUnknowns?` \xb7 ${e.totalUnknowns} unknown`:""):"";return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Handover Checklist</h1>
          <div class="sub">${e?s:"Each room's preparation, checked before the home is handed over"}</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._err?B`<div class="list"><div class="empty">${this._err}</div></div>`:void 0===this._d?B`<div class="list"><div class="empty">Reading…</div></div>`:!e||!e.rooms.length?B`<div class="list"><div class="empty">No room has a display to prepare yet.</div></div>`:e.rooms.map(t=>this._room(t))}
    </div>`}_room(t){let e=t.empty?B`<span class="chip">Nothing Claimed</span>`:t.fails?B`<span class="chip red">${t.fails} Issue${1===t.fails?"":"s"}</span>`:t.unknowns?B`<span class="chip amber">${t.unknowns} Unknown</span>`:B`<span class="chip green">Prepared</span>`;return B`<div class="card">
      <div class="ctop"><span class="cname">${t.area}</span>${e}</div>
      ${t.display?B`<div class="disp">${t.display}</div>`:K}
      ${t.empty?B`<div class="check dim">No preparation facts claimed for this display’s integration</div>`:K}
      ${t.rows.map(t=>B`<div class="check">
          <span class="mark ${t.state}">${"ok"===t.state?"✓":"fail"===t.state?"✗":"?"}</span>
          <span
            >${t.label}${t.via?B` <span class="dim">(${t.via})</span>`:K}${t.note?B` <span class="dim">— ${t.note}</span>`:K}${t.fix?B`<div class="dim fix">Fix: ${t.fix}</div>`:K}</span
          >
        </div>`)}
    </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._d=void 0,this._err="",this._first=!1}}eh.styles=[tA,d`
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .ctop {
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .cname {
        flex: 1;
        font-size: 15px;
      }
      .disp {
        margin-top: 2px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .check {
        display: flex;
        gap: 8px;
        align-items: baseline;
        margin-top: 8px;
        font-size: 14px;
      }
      .mark {
        font-weight: 700;
      }
      .mark.ok {
        color: #39d98a;
      }
      .mark.fail {
        color: #ff6b6b;
      }
      .mark.unknown {
        color: #e6c34d;
      }
      .dim {
        color: var(--secondary-text-color);
      }
      .fix {
        margin-top: 2px;
      }
    `],t([tp({attribute:!1})],eh.prototype,"hass",void 0),t([tp({type:Boolean})],eh.prototype,"narrow",void 0),t([tu()],eh.prototype,"_d",void 0),t([tu()],eh.prototype,"_err",void 0),eh=t([tc("proos-prepare")],eh);let ep={"claude-opus-5-5":"Claude Opus 5.5","claude-sonnet-5-5":"Claude Sonnet 5.5","claude-haiku-5-5":"Claude Haiku 5.5"},eu=t=>String(t||"").replace(/Home Assistant/g,"ProOS");class ev extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._loadAll())}updated(){document.title="Assist AI – ProOS"}async _get(t){try{let e=await this.hass.fetchWithAuth("/api/proos"+t,{cache:"no-store"});return[e.status,await e.json().catch(()=>null)]}catch(t){return[0,null]}}async _post(t,e){try{let s=await this.hass.fetchWithAuth("/api/proos"+t,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(e)});return[s.status,await s.json().catch(()=>null)]}catch(t){return[0,null]}}async _loadAll(){let[,t]=await this._get("/assist/status");this._st=t||{};let[e,s]=await this._get("/assist/connect");this._cx=200===e?s:{error:s&&s.error||(e?"HTTP "+e:"ProOS Core unreachable")},this._loadVoice();let[i,a]=await this._get("/users");this._people=200===i?(Array.isArray(a)?a:a&&a.users||[]).filter(t=>!t.system):[]}async _loadVoice(){let[t,e]=await this._get("/voice/status");this._voice=200===t?e:{error:403===t?"Installer sign-in required.":"Unavailable."}}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname);return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Assist AI</h1>
          <div class="sub">Served through ProOS Connect — no key is kept on this box</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._msg?B`<div class="msg">${this._msg}</div>`:K}
      <div class="card">
        <div class="h">Pro Assist</div>
        ${this._renderConnect()}
        <div class="row-btns"><button class="btn quiet small" @click=${this._testIt}>Test Pro Assist</button></div>
        ${this._test?B`<div class="out">${this._test}</div>`:K}
      </div>
      <div class="card">
        <div class="h">ProOS Voice</div>
        ${this._renderVoice()}
      </div>
      <div class="card">
        <div class="h">Try a Command</div>
        <div class="tryrow">
          <input id="try" placeholder="watch apple tv in the bedroom" autocapitalize="off" autocorrect="off" spellcheck="false"
            @keydown=${t=>"Enter"===t.key&&this._tryIt()} />
          <button class="btn quiet small" @click=${this._tryIt}>Try</button>
        </div>
        ${this._renderTry()}
      </div>
      ${this._st?B`<div class="card">
            <div class="h">Talk Live</div>
            ${"realtime_enabled"in this._st?this._renderTalkLive():B`<div class="out">Tech sign-in required.</div>`}
          </div>`:K}
    </div>`}_renderConnect(){let t=this._cx;if(!t)return B`<div class="out">Asking ProOS Connect…</div>`;if(t.error)return B`<div class="out"><b class="r">ProOS Connect couldn’t be read</b> · ${t.error}</div>`;let e=t.ready||{},s=t.box||{},i=this._st||{},a="approved"===s.status?B`<b class="g">Connected to ProOS Connect</b>${t.plan?B` · plan: ${t.plan}`:K}`:"pending"===s.status?B`<b class="a">Waiting for Approval on ProOS Connect</b> · approve this box on the Connect admin page`:"unreachable"===s.status?B`<b class="r">ProOS Connect Not Reached</b>${s.why?B` · ${s.why}`:K}`:B`<b class="r">Not Linked to ProOS Connect</b>${s.status?B` · ${s.status}`:K}`,o=(t,e)=>B`<span class="chip ${t?"green":""}">${t?"✓ ":""}${e}</span>`,r=t.usage||{},n=r.usage||{};return B`<div class="out">${a}</div>
      <div class="chips">
        ${o(e.anthropic||e.openai,"Pro Assist"+(i.model?" · "+(ep[i.model]||i.model):""))}
        ${o(e.openai,"Scene Pictures · Talk Live")} ${o(e.photos,"Photo Search")} ${o(e.push,"iPhone Alerts")}
        ${o(e.music,"Apple Music")}
      </div>
      ${r.ok?B`<div class="out">
            This Month · <b>$${Number(n.usd||0).toFixed(2)}</b> · ${n.calls||0} AI call${1===(n.calls||0)?"":"s"} ·
            ${n.pushes||0} alert${1===(n.pushes||0)?"":"s"} · ${n.photos||0} photo search${1===(n.photos||0)?"":"es"}
          </div>`:K}
      ${s.box_id?B`<div class="out dim">This box on Connect: ${s.box_id}</div>`:K}`}_renderVoice(){let t=this._voice;if(!t)return B`<div class="out">Loading…</div>`;if(t.error)return B`<div class="out">${t.error}</div>`;if(!(t.engines||[]).length)return B`<div class="out">No speech engine on the box yet — install one and it appears here.</div>`;let e=t.chosen_engine||t.engine,s=t=>eu(this.hass.states[t]?.attributes.friendly_name||t.replace(/^tts\./,"").replace(/_/g," ").replace(/\b\w/g,t=>t.toUpperCase())).replace(/\bProos\b/g,"ProOS");return B`${t.chosen_missing?B`<div class="out a">That engine is gone — the first one found is used.</div>`:K}
      <label
        >Engine
        <select id="veng" @change=${()=>this._saveVoice(!0)}>
          ${(t.engines||[]).map(t=>B`<option value=${t} ?selected=${e===t}>${s(t)}</option>`)}
        </select>
      </label>
      <label
        >Voice${t.voices_language?` (${t.voices_language})`:""}
        <select id="vvoice">
          <option value="">— engine default —</option>
          ${(t.voices||[]).map(e=>{let s=e.voice_id||e.id||e;return B`<option value=${s} ?selected=${t.voice===s}>${e.name||s}</option>`})}
        </select>
      </label>
      ${t.why?B`<div class="out dim">${t.why}</div>`:K}
      <div class="row-btns"><button class="btn small" @click=${()=>this._saveVoice(!1)}>Save Voice</button></div>`}_renderTry(){let t=this._try;if(!t)return K;if(t.msg)return B`<div class="out">${t.msg}</div>`;let e="instant"===t.road,s=t.recognised;return B`<div class="out">
      <b class=${e?"g":"a"}>${e?"Instant":"Goes to the AI"}</b> · ${eu(t.by||"")}<br />Would:
      ${eu(t.would||"")} ${t.says?B`<br />Says: “${t.says}”`:K}
      ${t.why?B`<br />Why: ${eu(t.why)}${!1===t.ai_ready?" — and no AI key is set, so it would not be answered.":""}`:K}
      <br /><span class="dim"
        >Heard as: ${s?(s.intent||"an activity sentence")+(s.sentence?" · “"+s.sentence+"”":""):"nothing"} ·
        ${String(t.recognise_ms)} ms to recognise</span
      >
    </div>`}_renderTalkLive(){let t=this._st,e=t.realtime_off_for||[];return B`<label class="sw"
        ><input type="checkbox" id="tl-home" .checked=${!!t.realtime_enabled} @change=${this._tlSave} /> <b>Talk Live for This Home</b></label
      >
      ${this._people.length?B`<div class="out">People</div>
            ${this._people.map(s=>B`<label class="sw indent"
                ><input type="checkbox" data-tl=${s.id} .checked=${0>e.indexOf(s.id)} ?disabled=${!t.realtime_enabled}
                  @change=${this._tlSave} />
                ${s.name||s.username||s.id}</label
              >`)}`:K}
      <label class="sw top"
        ><input type="checkbox" id="hl-auto" .checked=${!1!==t.health_auto} @change=${this._hlSave} />
        <b>Health Hands Problems to Assist</b></label
      >
      <div class="out indent2">${!1!==t.health_auto?"On":"Paused"}</div>`}async _testIt(){this._test="Testing…";let[t,e]=await this._post("/assist/test",{});this._test=t?e&&e.ok?"Provider responded — ready.":"Failed: "+(e&&e.error||"no response"):"ProOS Core unreachable"}async _saveVoice(t){let e={engine:this.renderRoot.querySelector("#veng")?.value||null};t||(e.voice=this.renderRoot.querySelector("#vvoice")?.value||null);let[s,i]=await this._post("/voice/default",e);this._msg=200===s?t?"Engine set — pick a voice":"ProOS voice saved":i&&i.error||"Save failed",this._loadVoice()}async _tryIt(){let t=(this.renderRoot.querySelector("#try")?.value||"").trim();if(!t){this._try={msg:"Type a sentence first."};return}this._try={msg:"Asking the box…"};let[e,s]=await this._post("/assist/tryit",{text:t});this._try=e?200!==e||s&&s.error?{msg:s&&s.error||"Failed"}:s:{msg:"ProOS Core unreachable"}}async _tlSave(){let t=this.renderRoot.querySelector("#tl-home");if(!t)return;let e=[];this.renderRoot.querySelectorAll("input[data-tl]").forEach(t=>{t.checked||e.push(t.getAttribute("data-tl")||"")});let[s]=await this._post("/assist/config",{realtime_enabled:!!t.checked,realtime_off_for:e});this._msg=200===s?"Talk Live saved":"Could not save Talk Live";let[,i]=await this._get("/assist/status");this._st=i||{}}async _hlSave(){let t=this.renderRoot.querySelector("#hl-auto");if(!t)return;let[e]=await this._post("/assist/config",{health_auto:!!t.checked});this._msg=200===e?t.checked?"Health hands problems to Assist":"Health hand-overs paused":"Could not save";let[,s]=await this._get("/assist/status");this._st=s||{}}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._st=null,this._cx=null,this._voice=null,this._people=[],this._test="",this._try=null,this._msg="",this._first=!1}}ev.styles=[tA,d`
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .h {
        font-size: 15px;
        font-weight: 500;
      }
      .out {
        margin-top: 8px;
        font-size: 13px;
        line-height: 1.45;
        color: var(--secondary-text-color);
      }
      .out b {
        font-weight: 600;
      }
      .g {
        color: #84d9b4;
      }
      .a {
        color: #e3a23c;
      }
      .r {
        color: #e0564b;
      }
      .dim {
        opacity: 0.6;
      }
      .chips {
        margin-top: 6px;
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
      }
      .row-btns {
        margin-top: 10px;
        display: flex;
        gap: 8px;
      }
      label {
        display: grid;
        gap: 6px;
        margin-top: 10px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }
      select,
      input:not([type="checkbox"]) {
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 14px;
      }
      .tryrow {
        display: flex;
        gap: 8px;
        margin-top: 10px;
      }
      .tryrow input {
        flex: 1;
      }
      label.sw {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 14px;
        color: var(--primary-text-color);
        cursor: pointer;
      }
      label.sw.indent {
        margin-left: 6px;
      }
      label.sw.top {
        margin-top: 14px;
      }
      .indent2 {
        margin-left: 28px;
        margin-top: 0;
      }
      .msg {
        margin-top: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
    `],t([tp({attribute:!1})],ev.prototype,"hass",void 0),t([tp({type:Boolean})],ev.prototype,"narrow",void 0),t([tu()],ev.prototype,"_st",void 0),t([tu()],ev.prototype,"_cx",void 0),t([tu()],ev.prototype,"_voice",void 0),t([tu()],ev.prototype,"_people",void 0),t([tu()],ev.prototype,"_test",void 0),t([tu()],ev.prototype,"_try",void 0),t([tu()],ev.prototype,"_msg",void 0),ev=t([tc("proos-assist-ai")],ev);class e_ extends tl{willUpdate(){if(this.hass&&!this._first){this._first=!0;let t=this._players();this._ent=t.includes("media_player.office_office")?"media_player.office_office":t[0]||"",this._loadProviders(),this._loadOrder(),this._ent&&this._loadSignIns()}}updated(){document.title="Music Services – ProOS"}disconnectedCallback(){super.disconnectedCallback(),this._tick++}_players(){return Object.keys(this.hass.states).filter(t=>t.startsWith("media_player.")).sort()}async _call(t,e){try{let s=await this.hass.fetchWithAuth("/api/proos"+t,void 0===e?{cache:"no-store"}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(e)});return[s.status,await s.json().catch(()=>null)]}catch(t){return[0,null]}}async _loadProviders(){let[t,e]=await this._call("/music/providers");this._prov=200===t?{list:(e&&e.providers||[]).filter(t=>t&&"music"===t.type&&"builtin"!==t.domain)}:{error:e&&e.error||(t?"HTTP "+t:"ProOS Core unreachable")}}async _loadOrder(){let[t,e]=await this._call("/music/order");if(200!==t){this._orderErr=e&&e.error||"Couldn’t reach ProOS Core";return}let s=e&&e.order||[],i=e&&e.services||[];this._order=s.concat(i.filter(t=>!s.some(e=>e.toLowerCase()===String(t).toLowerCase()))),this._orderSrc=e&&e.source,this._orderErr=""}async _loadSignIns(){this._mi={msg:"Asking the speaker…"};let[t,e]=await this._call("/speakers/music/services?entity_id="+encodeURIComponent(this._ent));this._mi=t?200!==t?{error:e&&e.error||"Failed"}:e:{msg:"ProOS Core unreachable"}}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname);return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Music Services</h1>
          <div class="sub">Streaming and library sources, which one plays first, and each speaker’s sign-ins</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._msg?B`<div class="msg">${this._msg}</div>`:K}
      ${this._renderEngine()}
      <div class="card">
        <div class="h">Service Order</div>
        <div class="out">
          When someone asks for music by name, the services are searched in this order and the first one that has it plays.
          Unlisted services follow, streaming before radio.
        </div>
        ${this._renderOrder()}
      </div>
      <div class="card">
        <div class="h">Speaker Sign-Ins</div>
        <div class="out">The services a speaker answers for, and a sign-in for one it doesn’t. ProOS never sees the password.</div>
        <label
          >Speaker
          <select
            @change=${t=>{this._ent=t.target.value,this._signin=null,this._loadSignIns()}}
          >
            ${this._players().map(t=>B`<option value=${t} ?selected=${t===this._ent}>${this.hass.states[t].attributes.friendly_name||t}</option>`)}
          </select>
        </label>
        ${this._renderSignIns()}
      </div>
    </div>`}_renderEngine(){let t=this._prov;return t?t.error?B`<div class="card">
        <div class="h">ProOS Music</div>
        <div class="out"><b class="a">Not linked</b> · ${t.error.split(" — ")[0]}</div>
        <div class="out dim">Music services, the library rescan and the engine’s settings appear here once ProOS Music is linked.</div>
      </div>`:B`<div class="card">
      <div class="h">ProOS Music <span class="chip green">✓ Linked</span></div>
      <div class="rowline">
        <div>
          Re-read the library
          <div class="d">Use after adding a service, or when something new is missing from the resident’s Music page</div>
        </div>
        <button class="btn quiet small" @click=${this._rescan}>Rescan</button>
      </div>
      ${!t.list.length?B`<div class="out">No services yet</div>`:t.list.map(t=>{let e=!1!==t.enabled,s=t.health&&"stream_refused"===t.health.state?t.health:null,i=t.name||t.domain,a="rm:"+t.instance_id;return B`<div class="rowline">
              <div>
                ${i}
                ${s?B`<div class="d r">${s.headline}</div>
                      <div class="d">${(s.note||"")+" "+(s.fix_here||"")}</div>`:B`<div class="d ${t.last_error?"r":""}">${t.last_error?String(t.last_error):t.domain}</div>`}
              </div>
              <div class="btns">
                <button class="btn quiet small" @click=${()=>this._remove(t.instance_id,i)}>
                  ${this._armed===a?"Tap Again to Remove":"Remove"}
                </button>
                <button class="btn small ${e?"":"quiet"}" @click=${()=>this._toggle(t.instance_id,!e)}>${e?"On":"Off"}</button>
              </div>
            </div>`})}
      <div class="out dim">Signing a service in or changing its settings is done from ProOS Music’s own forms — not on this page yet.</div>
    </div>`:B`<div class="card"><div class="h">ProOS Music</div><div class="out">Checking…</div></div>`}_renderOrder(){if(this._orderErr)return B`<div class="out r">${this._orderErr}</div>`;if(!this._order.length)return B`<div class="out"><b>No Services Found</b> · none of this home’s speakers reported a music service</div>`;let t=this._order.length;return B`${this._order.map((e,s)=>B`<div class="rowline">
          <div>${s+1}. ${e}</div>
          <div class="btns">
            <button class="btn quiet small" ?disabled=${0===s} @click=${()=>this._move(s,-1)}>Up</button>
            <button class="btn quiet small" ?disabled=${s===t-1} @click=${()=>this._move(s,1)}>Down</button>
          </div>
        </div>`)}
      ${"option"===this._orderSrc?B`<div class="out dim">The order currently comes from the add-on options.</div>`:K}
      <div class="row-btns">
        <button class="btn small" @click=${()=>this._saveOrder(!1)}>Save Order</button>
        <button class="btn quiet small" @click=${()=>this._saveOrder(!0)}>Clear</button>
      </div>`}_renderSignIns(){let t=this._mi;if(!t)return K;if(t.msg)return B`<div class="out">${t.msg}</div>`;if(t.error)return B`<div class="out r">${t.error}</div>`;let e=t.services||[],s=t.not_shown||[],i=t.connect||[];return B`${!e.length&&!s.length&&!i.length?B`<div class="out">No services on this speaker.</div>`:K}
      ${e.map(t=>B`<div class="out">
          <b class="g">Answers</b> · ${t.service}${t.own_sign_in?" · ProOS sign-in":""}${(t.accounts||[]).filter(t=>t.name).length?B` <span class="dim">· ${(t.accounts||[]).filter(t=>t.name).map(t=>t.name).join(", ")}</span>`:K}
        </div>`)}
      ${s.map(t=>B`<div class="out"><b class="a">Not shown</b> · ${t}</div>`)}
      ${i.length?B`<div class="row-btns wrap">
            ${i.map(t=>B`<button class="btn quiet small" @click=${()=>this._connect(t.service_id,t.service)}>Connect ${t.service}</button>`)}
          </div>`:K}
      ${this._signin?this._renderSignin():K}`}_renderSignin(){let t=this._signin;return t.error?B`<div class="out r">${t.error}</div>`:B`<div class="out">
      Sign in to ${t.name} on its own page — ProOS never sees the password.
      <div class="row-btns"><a class="btn small" href=${t.url} target="_blank" rel="noopener">Open ${t.name} Sign-In</a></div>
      ${t.code?B`<div>Code: <b>${t.code}</b></div>`:K}
      <div>${t.wait}</div>
    </div>`}_move(t,e){let s=t+e;if(s<0||s>=this._order.length)return;let i=this._order.slice();[i[t],i[s]]=[i[s],i[t]],this._order=i}async _saveOrder(t){let[e,s]=await this._call("/music/order",{order:t?[]:this._order});this._msg=200===e?t?"Order Cleared":"Order Saved":s&&s.error||"Not saved",this._loadOrder()}async _rescan(){this._msg="Re-reading the music services…";let[t,e]=await this._call("/music/sync",{});this._msg=200===t?"Rescan started — new music appears as it finishes":e&&e.error||"The music engine refused the rescan"}async _toggle(t,e){let[s]=await this._call("/music/providers/"+encodeURIComponent(t)+"/enabled",{enabled:e});200!==s&&(this._msg="Could not update"),this._loadProviders()}async _remove(t,e){if(!t){this._msg="No instance id for this service";return}let s="rm:"+t;if(this._armed!==s){this._armed=s,setTimeout(()=>{this._armed===s&&(this._armed="")},4e3);return}this._armed="";let[i,a]=await this._call("/music/providers/"+encodeURIComponent(t)+"/remove",{});this._msg=200===i?e+" removed":a&&a.error||"Remove failed",this._loadProviders()}async _connect(t,e){let s=this._ent,[i,a]=await this._call("/speakers/music/connect",{entity_id:s,service_id:t});if(200!==i||!a||!a.url){this._signin={error:a&&a.error||"Failed"};return}this._signin={name:e,url:a.url,code:a.code,wait:"Waiting for the sign-in…"};let o=++this._tick,r=Date.now();for(;o===this._tick&&Date.now()-r<9e5;){if(await new Promise(t=>{setTimeout(t,3e3)}),o!==this._tick)return;let[e,i]=await this._call("/speakers/music/connect/finish",{entity_id:s,service_id:t});if(200!==e&&0!==e){this._signin={...this._signin,wait:i&&i.error||"Failed"};return}if(i&&i.ok){this._signin=null,this._loadSignIns();return}}}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._prov=null,this._order=[],this._orderSrc=null,this._orderErr="",this._ent="",this._mi=null,this._signin=null,this._msg="",this._armed="",this._first=!1,this._tick=0}}e_.styles=[tA,d`
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .h {
        font-size: 15px;
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 8px;
      }
      .out {
        margin-top: 8px;
        font-size: 13px;
        line-height: 1.45;
        color: var(--secondary-text-color);
      }
      .out b {
        font-weight: 600;
      }
      .g {
        color: #84d9b4;
      }
      .a {
        color: #e3a23c;
      }
      .r {
        color: #e0564b;
      }
      .dim {
        opacity: 0.6;
      }
      .rowline {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        padding: 10px 0;
        border-top: 0.5px solid rgba(255, 255, 255, 0.08);
        font-size: 14px;
      }
      .rowline:first-of-type {
        margin-top: 8px;
      }
      .d {
        font-size: 11px;
        color: var(--secondary-text-color);
        margin-top: 3px;
      }
      .btns,
      .row-btns {
        display: flex;
        gap: 8px;
        flex-shrink: 0;
      }
      .row-btns {
        margin-top: 10px;
      }
      .row-btns.wrap {
        flex-wrap: wrap;
      }
      a.btn {
        text-decoration: none;
      }
      label {
        display: grid;
        gap: 6px;
        margin-top: 10px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }
      select {
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 14px;
      }
      .msg {
        margin-top: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
    `],t([tp({attribute:!1})],e_.prototype,"hass",void 0),t([tp({type:Boolean})],e_.prototype,"narrow",void 0),t([tu()],e_.prototype,"_prov",void 0),t([tu()],e_.prototype,"_order",void 0),t([tu()],e_.prototype,"_orderSrc",void 0),t([tu()],e_.prototype,"_orderErr",void 0),t([tu()],e_.prototype,"_ent",void 0),t([tu()],e_.prototype,"_mi",void 0),t([tu()],e_.prototype,"_signin",void 0),t([tu()],e_.prototype,"_msg",void 0),t([tu()],e_.prototype,"_armed",void 0),e_=t([tc("proos-music")],e_);class em extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="The Rack – ProOS"}async _load(){this._rack=null,this._err="";try{let t=await this.hass.callWS({type:"integration/descriptions"}),e={},s=new Set,i=t=>{for(let[a,o]of Object.entries(t||{}))s.add(a),o&&o.name&&(e[a]=o.name),o&&o.integrations&&i(o.integrations)};i((t.core||{}).integration),i((t.custom||{}).integration);let a=[...s],o=[];for(let t=0;t<a.length;t+=100){let e=a.slice(t,t+100);try{o.push(...await this.hass.callWS({type:"manifest/list",integrations:e})||[])}catch(t){for(let t of e)try{o.push(...await this.hass.callWS({type:"manifest/list",integrations:[t]})||[])}catch(t){}}}let r=await this.hass.callWS({type:"config/entity_registry/list"})||[],n=await (0,t4.getConfigEntries)(this.hass),l={};n.forEach(t=>{l[t.domain]=(l[t.domain]||0)+1});let d={ir:[],rf:[],wired:[],adapters:{ir:[],rf:[]},read:o.length};o.forEach(t=>{if(!t||!t.domain)return;let s=t.dependencies||[],i=t.connectivity||[],a={domain:t.domain,name:t.name||e[t.domain]||t.domain,set:l[t.domain]||0,flow:!!t.config_flow};(i.includes("infrared")||s.includes("infrared"))&&d.ir.push(a),(i.includes("rf")||s.includes("radio_frequency"))&&d.rf.push(a),(i.includes("serial")||i.includes("modbus")||!i.length&&s.includes("usb")&&!t.usb&&"hardware"!==t.integration_type&&"bluetooth"!==t.domain)&&d.wired.push(a)}),[d.ir,d.rf,d.wired].forEach(t=>t.sort((t,e)=>t.name.localeCompare(e.name)));let c=r.map(t=>t.entity_id);d.adapters={ir:c.filter(t=>t.startsWith("infrared.")),rf:c.filter(t=>t.startsWith("radio_frequency."))},this._rack=d}catch(t){this._err="The platform did not answer"}}_name(t){let e=this.hass.states[t];return e&&e.attributes.friendly_name||t}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname);return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>The Rack</h1>
          <div class="sub">Gear the network can’t reach — infrared, 433 MHz radio and wired ports</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._err?B`<div class="card"><div class="out">${this._err}.</div></div>`:!this._rack?B`<div class="card"><div class="out">Reading the platform’s list…</div></div>`:this._body(this._rack)}
    </div>`}_body(t){let e=(t,e)=>B`<div class="rowline">
      <div>
        ${e}${t.length?B`<div class="d">${t.map(t=>this._name(t)).join(", ")}</div>`:K}
      </div>
      <span class="chip ${t.length?"green":"amber"}">${t.length?"Ready":"None on This Box"}</span>
    </div>`,s=(t,e,s)=>B`<div class="card">
      <div class="h">${t} · ${s.length}</div>
      ${s.length?s.map(t=>this._row(t)):B`<div class="out">None in this platform version.</div>`}
      ${e?B`<div class="out dim">${e}</div>`:K}
    </div>`;return B`<div class="card">
        <div class="h">Adapters on This Box <button class="btn quiet small push" @click=${this._load}>Read Again</button></div>
        ${e(t.adapters.ir,"Infrared")} ${e(t.adapters.rf,"433 MHz Radio")}
        <div class="out dim">
          RS-232 and serial: each setup lists the ports this box can see — a Connect AUX-2, a USB serial cable or an ESPHome serial
          proxy.
        </div>
      </div>
      ${s("Infrared",t.adapters.ir.length?"":"Needs an infrared adapter first — an ESPHome infrared proxy such as the Seeed XIAO IR Mate. Until one is added, a setup has nothing to send through.",t.ir)}
      ${s("433 MHz Radio",t.adapters.rf.length?"":"Needs a 433 MHz radio adapter first — an ESPHome radio proxy.",t.rf)}
      ${s("Wired to a Port (RS-232, RS-485, Modbus)","",t.wired)}`}_row(t){let e=B`<img
      class="logo"
      alt=""
      src=${(0,t8.brandsUrl)({domain:t.domain,type:"icon",darkOptimized:!0},this.hass.auth.data.hassUrl)}
      crossorigin="anonymous"
      referrerpolicy="no-referrer"
      @error=${t=>{t.target.style.visibility="hidden"}}
    />`;return t.flow?B`<a class="rowline link" href=${"/config/integrations/dashboard/add?domain="+encodeURIComponent(t.domain)}>
      <div class="nm">${e}<span>${t.name}${t.set?B`<div class="d">${t.set} Set Up</div>`:K}</span></div>
      <span class="go">${t.set?"Add Another":"Set Up"} ›</span>
    </a>`:B`<div class="rowline">
        <div class="nm">${e}<span>${t.name}</span></div>
        <span class="d">Set Up by File Only</span>
      </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._rack=null,this._err="",this._first=!1}}em.styles=[tA,d`
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .h {
        font-size: 15px;
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 8px;
      }
      .push {
        margin-left: auto;
      }
      .out {
        margin-top: 8px;
        font-size: 13px;
        line-height: 1.45;
        color: var(--secondary-text-color);
      }
      .dim {
        opacity: 0.6;
      }
      .rowline {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        padding: 10px 0;
        border-top: 0.5px solid rgba(255, 255, 255, 0.08);
        font-size: 14px;
        color: var(--primary-text-color);
      }
      .rowline:first-of-type {
        margin-top: 8px;
      }
      a.link {
        text-decoration: none;
        cursor: pointer;
      }
      a.link:active {
        background: rgba(255, 255, 255, 0.04);
      }
      .nm {
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .logo {
        width: 24px;
        height: 24px;
        object-fit: contain;
        flex-shrink: 0;
      }
      .d {
        font-size: 11px;
        color: var(--secondary-text-color);
        margin-top: 3px;
      }
      .go {
        font-size: 13px;
        color: var(--secondary-text-color);
        flex-shrink: 0;
      }
      .chip.amber {
        color: #e3a23c;
      }
    `],t([tp({attribute:!1})],em.prototype,"hass",void 0),t([tp({type:Boolean})],em.prototype,"narrow",void 0),t([tu()],em.prototype,"_rack",void 0),t([tu()],em.prototype,"_err",void 0),em=t([tc("proos-rack")],em);class eg extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._loadShare(),this._loadTriggers(),this._loadMatter())}updated(){document.title="Other Control Systems – ProOS"}async _call(t,e){try{let s=await this.hass.fetchWithAuth("/api/proos"+t,void 0===e?{cache:"no-store"}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(e)});return[s.status,await s.json().catch(()=>({}))]}catch(t){return[0,null]}}async _loadShare(){let[t,e]=await this._call("/share/status");this._sh=200===t?e:{err:"Core did not answer"}}async _loadTriggers(){let[t,e]=await this._call("/triggers");this._tr=200===t?e:{err:"Core did not answer"}}async _loadMatter(){let[t,e]=await this._call("/matterhub");this._mh=200===t?e:{err:e&&e.error||"Core did not answer"}}_arm(t){return this._armed===t?(this._armed="",!0):(this._armed=t,setTimeout(()=>{this._armed===t&&(this._armed="")},4e3),!1)}_ent(t){let e=this.hass.states[t];return e&&e.attributes.friendly_name||t}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname);return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Other Control Systems</h1>
          <div class="sub">Share room activity, let another system start activities, and publish to Google and Alexa</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._msg?B`<div class="msg">${this._msg}</div>`:K} ${this._shareCard()} ${this._triggersCard()}
      ${this._matterCard()}
    </div>`}_row(t,e,s){return B`<div class="rowline">
      <div>${t}${s?B`<div class="d">${s}</div>`:K}</div>
      <div class="rr">${e}</div>
    </div>`}_chip(t,e){return B`<span class="chip ${t?"green":"amber"}">${e}</span>`}_shareCard(){let t=this._sh,e=B`<div class="h">Share Room Activity Over MQTT</div>`;if(!t)return B`<div class="card">${e}<div class="out">Reading…</div></div>`;if(t.err)return B`<div class="card">${e}<div class="out">${t.err}.</div></div>`;let s=t.broker||{},i=s.installed&&s.running&&t.mqtt_loaded,a=!!t.sharing,o=(location.hostname||"").replace(/^\[|\]$/g,""),r=t.shared||[];return B`<div class="card">
      ${e}
      <div class="sec">Status</div>
      ${this._row("Sharing",B`<button class="btn small ${a?"":"quiet"}" ?disabled=${!i} @click=${()=>this._setShare(!a)}>${a?"On":"Off"}</button>`,a&&!1===t.up_to_date?"The room list changed — switch off and on to update":"")}
      ${this._row("Broker (Mosquitto)",this._chip(s.installed&&s.running,s.installed?s.running?"Running":"Installed, Not Running":"Not Installed"))}
      ${this._row("Platform MQTT",this._chip(t.mqtt_loaded,t.mqtt_loaded?"Connected":"Not Set Up"))}
      <div class="sec">Connect the Other System</div>
      ${this._row("Broker Address",B`<code>${o}</code>`)} ${this._row("Port",B`<code>${s.port||1883}</code>`)}
      ${this._row("Logins",(t.logins||[]).length?t.logins.join(", "):"None Yet")}
      <div class="form">
        <label>Username<input id="shr-user" autocomplete="off" /></label>
        <label>Password<input id="shr-pass" type="password" autocomplete="new-password" /></label>
        <button class="btn small" @click=${this._saveLogin}>Save Login</button>
      </div>
      <div class="out dim">The password is never shown again.</div>
      <div class="sec">What Is Shared · ${r.length}</div>
      ${r.length?r.map(t=>this._row(this._ent(t.entity_id),B`<code>${t.topic}</code>`)):B`<div class="out">No ProOS room states yet.</div>`}
    </div>`}_what(t){let e=(this._tr&&this._tr.targets||[]).find(e=>e.entity_id===t);return e?e.name:t||"nothing"}_triggersCard(){let t=this._tr,e=B`<div class="h">
      Outside Triggers <button class="btn quiet small push" @click=${this._loadTriggers}>Read Again</button>
    </div>`;if(!t)return B`<div class="card">${e}<div class="out">Reading…</div></div>`;if(t.err)return B`<div class="card">${e}<div class="out">${t.err}.</div></div>`;let s=t.triggers||[],i=(t,e)=>e?B`<div class="rowline">
            <div><div class="d">${t}</div><code class="wrap">${e}</code></div>
            <button class="btn quiet small" @click=${()=>this._copy(e)}>Copy</button>
          </div>`:K;return B`<div class="card">
      ${e}
      <div class="sec">Triggers · ${s.length}</div>
      ${!s.length?B`<div class="out">No Outside Triggers yet.</div>`:K}
      ${s.map(t=>{let e=t.last_used?new Date(t.last_used).toLocaleString():"Never";return B`<div class="trg">
          ${this._row(t.name,B`<button class="btn quiet small" @click=${()=>this._test(t)}>${this._armed==="t:"+t.id?"Tap Again to Test":"Test"}</button>
              <button class="btn quiet small" @click=${()=>this._removeTrigger(t)}>
                ${this._armed==="r:"+t.id?"Tap Again to Remove":"Remove"}
              </button>`,"Starts "+this._what(t.target)+" · Last Used "+e)}
          ${i("At Home",t.addresses&&t.addresses.home)} ${i("Away (ProOS Connect)",t.addresses&&t.addresses.away)}
        </div>`})}
      <div class="sec">Make an Outside Trigger</div>
      <div class="form">
        <label>Name<input id="trg-name" placeholder="e.g. Doorbell Pressed" autocomplete="off" /></label>
        <label
          >Starts
          <select id="trg-target">
            <option value="">Choose an Activity or Scene…</option>
            ${(t.targets||[]).map(t=>B`<option value=${t.entity_id}>${t.name}${t.entity_id.startsWith("scene.")?" (Scene)":""}</option>`)}
          </select>
        </label>
        <button class="btn small" @click=${this._makeTrigger}>Make</button>
      </div>
      ${!t.away?B`<div class="out dim">The away address appears once ProOS Connect’s line to this home is open.</div>`:K}
    </div>`}_matterCard(){let t=this._mh,e=B`<div class="h">Google and Alexa</div>`,s=t=>B`<div class="card">${e}<div class="out">${t}</div></div>`;if(!t)return s("Reading…");if(t.err)return s(t.err+".");if(!t.installed)return s("The Matter Hub is not on this box.");if(!t.running)return s("The Matter Hub is installed but not running.");let i=t.bridges||[],a=Object.values(this.hass.areas||{}).sort((t,e)=>String(t.name).localeCompare(String(e.name)));return B`<div class="card">
      ${e}
      ${i.map(t=>{let e;return B`<div class="sec">${t.name}</div>
          ${this._row("Status",this._chip("running"===t.status,(e=String(t.status||""))?e.charAt(0).toUpperCase()+e.slice(1):"Not Read"),t.reason||"")}
          ${this._row("Devices",null==t.devices?"Not Read":String(t.devices))}
          ${(t.failed||[]).length?this._row("Not Published",String(t.failed.length),t.failed.map(t=>this._ent(t.entity_id)+" — "+t.reason).join(" · ")):K}
          ${this._row("Paired With",(t.controllers||[]).length?t.controllers.join(", "):"Nothing Yet")}
          ${t.code?this._row("Pairing Code",B`<code class="big">${t.code}</code>`):K}
          ${t.proos?B`<div class="rowline">
                <div class="d">Removing it takes these devices out of Google Home and Alexa.</div>
                <button class="btn quiet small" @click=${()=>this._removeBridge(t)}>
                  ${this._armed==="b:"+t.id?"Tap Again to Remove":"Remove Bridge"}
                </button>
              </div>`:K}`})}
      ${!i.some(t=>t.proos)?B`<div class="sec">Make a Test Bridge</div>
            <div class="form">
              <label
                >Room
                <select id="mh-area">
                  <option value="">Choose a Room…</option>
                  ${a.map(t=>B`<option value=${t.area_id}>${t.name}</option>`)}
                </select>
              </label>
              <button class="btn small" @click=${this._makeBridge}>Make Test Bridge</button>
            </div>
            <div class="out dim">The test bridge carries that room’s lights.</div>`:K}
    </div>`}_val(t){return(this.renderRoot.querySelector("#"+t)?.value||"").trim()}async _setShare(t){let[e,s]=await this._call("/share/config",{enabled:t});200===e?(this._sh=s,this._msg=t?"Sharing on":"Sharing off"):this._msg=s&&s.error||"Couldn’t change sharing"}async _saveLogin(){let t=this._val("shr-user"),e=this.renderRoot.querySelector("#shr-pass"),s=e?e.value:"";if(!t||!s){this._msg="Type a username and a password";return}let[i,a]=await this._call("/share/login",{username:t,password:s});e&&(e.value=""),200===i?(this._sh=a,this._msg="Login saved — the broker restarted"):this._msg=a&&a.error||"Couldn’t save the login"}async _trgPost(t,e,s){let[i,a]=await this._call("/triggers"+t,e||{});200===i?this._msg=a&&a.made&&!1===a.made.ready?"Made — the platform has not started it yet; Read Again in a moment":s:this._msg=a&&a.error||"Not done",await this._loadTriggers()}_makeTrigger(){let t=this._val("trg-name"),e=this._val("trg-target");if(!t||!e){this._msg="Name it, and pick what it starts";return}this._trgPost("",{name:t,target:e},"Outside Trigger made")}_test(t){this._arm("t:"+t.id)&&this._trgPost("/"+encodeURIComponent(t.id)+"/test",{},"Called — "+this._what(t.target)+" should be starting")}_removeTrigger(t){this._arm("r:"+t.id)&&this._trgPost("/"+encodeURIComponent(t.id)+"/remove",{},"Removed")}async _copy(t){try{await navigator.clipboard.writeText(t),this._msg="Address copied"}catch(t){this._msg="Copy did not work — select the address and copy it"}}async _mhPost(t,e,s){let[i,a]=await this._call("/matterhub"+t,e||{});this._msg=200===i?s:a&&a.error||"Not done",await this._loadMatter()}_makeBridge(){let t=this._val("mh-area");if(!t){this._msg="Pick a room";return}this._mhPost("/test",{area_id:t},"ProOS Bridge made")}_removeBridge(t){this._arm("b:"+t.id)&&this._mhPost("/"+encodeURIComponent(t.id)+"/remove",{},"Bridge removed")}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._sh=null,this._tr=null,this._mh=null,this._msg="",this._armed="",this._first=!1}}eg.styles=[tA,d`
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .h {
        font-size: 15px;
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 8px;
      }
      .push {
        margin-left: auto;
      }
      .sec {
        margin-top: 14px;
        font-size: 12px;
        letter-spacing: 0.4px;
        text-transform: uppercase;
        color: var(--secondary-text-color);
      }
      .out {
        margin-top: 8px;
        font-size: 13px;
        line-height: 1.45;
        color: var(--secondary-text-color);
      }
      .dim {
        opacity: 0.6;
      }
      .rowline {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        padding: 10px 0;
        border-top: 0.5px solid rgba(255, 255, 255, 0.08);
        font-size: 14px;
      }
      .rr {
        display: flex;
        gap: 8px;
        flex-shrink: 0;
        color: var(--secondary-text-color);
      }
      .d {
        font-size: 11px;
        color: var(--secondary-text-color);
        margin-top: 3px;
      }
      code {
        font-size: 12px;
        background: rgba(255, 255, 255, 0.06);
        padding: 2px 6px;
        border-radius: 6px;
      }
      code.wrap {
        display: inline-block;
        margin-top: 3px;
        word-break: break-all;
      }
      code.big {
        font-size: 17px;
        letter-spacing: 1px;
      }
      .chip.amber {
        color: #e3a23c;
      }
      .trg {
        margin-bottom: 6px;
      }
      .form {
        display: grid;
        gap: 10px;
        margin-top: 10px;
      }
      .form .btn {
        justify-self: start;
      }
      label {
        display: grid;
        gap: 6px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }
      select,
      input {
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 14px;
      }
      .msg {
        margin-top: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
    `],t([tp({attribute:!1})],eg.prototype,"hass",void 0),t([tp({type:Boolean})],eg.prototype,"narrow",void 0),t([tu()],eg.prototype,"_sh",void 0),t([tu()],eg.prototype,"_tr",void 0),t([tu()],eg.prototype,"_mh",void 0),t([tu()],eg.prototype,"_msg",void 0),t([tu()],eg.prototype,"_armed",void 0),eg=t([tc("proos-other-systems")],eg);class eb extends tl{connectedCallback(){super.connectedCallback(),this._timer=window.setInterval(()=>this._load(),5e3)}disconnectedCallback(){super.disconnectedCallback(),this._timer&&window.clearInterval(this._timer)}willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="Savant – ProOS"}async _call(t,e){try{let s=await this.hass.fetchWithAuth("/api/proos"+t,void 0===e?{cache:"no-store"}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(e)});return[s.status,await s.json().catch(()=>null)]}catch(t){return[0,null]}}async _load(){let[t,e]=await this._call("/savant/status");this._st=200===t?e:null}async _loadActs(t){if(!t||this._acts[t])return;this._acts={...this._acts,[t]:[]};let[e,s]=await this._call("/rooms/"+encodeURIComponent(t)+"/activities"),i=200===e?(s&&s.activities||[]).filter(t=>t.script).map(t=>({label:t.label||t.key||t.script,script:t.script})):[];this._acts={...this._acts,[t]:i}}async _enable(t){let[e,s]=await this._call("/savant/config",{enabled:t});200===e?(this._st=s,this._msg=t?"Savant feed on":"Savant feed off"):this._msg="Could not change the Savant feed"}async _map(t,e,s){let i={zone:t};"area"===e?i.area=s:(i.value=e,i.target=s);let[a,o]=await this._call("/savant/map",i);200===a?(this._st=o,this._msg="Saved"):this._msg="Could not save"}async _profile(t){t.preventDefault();try{let t=await this.hass.fetchWithAuth("/api/proos/savant/profile");if(!t.ok)throw Error();let e=URL.createObjectURL(await t.blob()),s=document.createElement("a");s.href=e,s.download="proos_avbridge.xml",s.click(),setTimeout(()=>URL.revokeObjectURL(e),5e3)}catch(t){this._msg="The profile could not be downloaded"}}_room(t){return this.hass.areas[t]?.name||t}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname),e=this._st;return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Savant</h1>
          <div class="sub">Savant as the UI layer — its remotes and screens start ProOS activities, ProOS drives the devices</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._msg?B`<div class="msg">${this._msg}</div>`:K}
      ${void 0===e?B`<div class="card"><div class="out">Reading…</div></div>`:null===e?B`<div class="card"><div class="t">Savant</div><div class="out">Core did not answer.</div></div>`:this._body(e)}
    </div>`}_body(t){let e=!!t.enabled,s=e&&t.connected,i=t.port||25804,a=(location.hostname||"").replace(/^\[|\]$/g,""),o=Object.keys(t.rooms||{}).sort((t,e)=>this._room(t).localeCompare(this._room(e))),r=Object.keys(t.zones||{}).sort(),n=t.zone_map||{},l=Object.values(this.hass.areas).sort((t,e)=>t.name.localeCompare(e.name)),d=Object.keys(t.rooms||{}).sort();return B`<div class="cols">
      <div class="col">
        <div class="card">
          <div class="hrow">
            <div><div class="t">Savant Bridge</div><div class="s">ProOS AV Bridge · TCP ${i}</div></div>
            <button class="btn small ${e?"":"quiet"}" @click=${()=>this._enable(!e)}>${e?"On":"Off"}</button>
          </div>
          <div class="row"><span class="dot ${s?"on":e?"bad":""}"></span><span class="nm">Host Link</span><span class="v">${!e?"Bridge off":s?`Connected \xb7 ${t.clients} session${1===t.clients?"":"s"}`:"No host connected"}</span></div>
          <div class="row"><span class="dot ${null!=t.ping_age&&t.ping_age<90?"on":""}"></span><span class="nm">Last Ping</span><span class="v">${(t=>{if(null==t)return"never";let e=Math.round(t);return e<60?e+" s ago":e<3600?Math.round(e/60)+" min ago":Math.round(e/3600)+" h ago"})(t.ping_age)}</span></div>
        </div>
        <div class="card">
          <div class="t">Outbound State</div>
          <div class="s">ProOS → Savant · <code>Activity_&lt;room&gt;</code> · <code>TVPowerStatus_&lt;room&gt;</code></div>
          ${o.length?o.map(e=>{let s=t.rooms[e]||{};return B`<div class="row"><span class="nm">${this._room(e)}</span><span class="v">${s.act||"—"}${s.dsp?" · TV "+String(s.dsp).toUpperCase():""}</span></div>`}):B`<div class="s">No rooms published</div>`}
        </div>
        <div class="card">
          <div class="t">Inbound Reports</div>
          <div class="s">Savant → ProOS · <code>ReportZone</code></div>
          ${r.length?r.map(e=>{let s=t.zones[e]||{},i=n[e]||{},a=i.area||"";a&&this._loadActs(a);let o=this._acts[a]||[],r=Object.keys(s).filter(t=>"_at"!==t&&["service","state","activity","power"].includes(t.toLowerCase())),d=Object.keys(s).filter(t=>"_at"!==t&&!r.includes(t));return B`<div class="row">
                    <span class="nm"><b>${e}</b>${d.length?B` <span class="v">· ${d.map(t=>t+" "+s[t]).join(" · ")}</span>`:K}</span>
                    <select @change=${t=>this._map(e,"area",t.target.value)}>
                      <option value="">— which ProOS room —</option>
                      ${l.map(t=>B`<option value=${t.area_id} ?selected=${t.area_id===a}>${t.name}</option>`)}
                    </select>
                  </div>
                  ${r.map(t=>{let r=String(s[t]),n=(i.services||{})[r]||"";return B`<div class="row in">
                      <span class="nm">${t} <span class="v">${r}</span></span>
                      ${a?B`<select @change=${t=>this._map(e,r,t.target.value)}>
                            <option value="">— does nothing —</option>
                            ${o.map(t=>B`<option value=${t.script} ?selected=${t.script===n}>${t.label}</option>`)}
                          </select>`:B`<span class="v">choose the room first</span>`}
                    </div>`})}`}):B`<div class="s">No reports since Core started</div>`}
        </div>
      </div>
      <div class="col">
        <div class="card">
          <div class="t">Overview</div>
          <ol>
            <li>Savant UI and remotes trigger ProOS activities (<code>ReportZone</code>).</li>
            <li>ProOS publishes each room's activity and TV power to Savant.</li>
            <li>ProOS owns device control; Savant runs as the UI layer.</li>
          </ol>
        </div>
        <div class="card">
          <div class="t">Blueprint Programming</div>
          <ol>
            <li>
              <b>Profile</b> —
              ${t.profile_shipped?B`<a href="#" @click=${this._profile}>Download</a> ProOS AV Bridge; import via Preferences › Libraries › Import.`:"Not in this build of Core."}
            </li>
            <li><b>Wiring</b> — IP <b>${a}</b>, TCP ${i}.</li>
            <li>
              <b>Savant → ProOS</b> — in each service PowerOn: ProOS AV Bridge › <code>ReportZone</code>, Zone = room id, Key =
              <code>service</code>, Value = activity id, one argument per row. PowerOff: Value = <code>off</code>.
            </li>
            <li><b>ProOS → Savant</b> — state trigger on <code>Activity_&lt;room&gt;</code>: = activity id → service PowerOn; = <code>off</code> → PowerOff.</li>
            <li><b>Device control</b> — remove Savant's device commands from those PowerOns; ProOS drives the devices.</li>
          </ol>
          ${d.length?B`<div class="s ids">Room ids: ${d.map(t=>B`<code>${t}</code> `)}</div>`:K}
          <div class="s ids">Activity ids: <code>watch_apple_tv</code> <code>watch_shield</code> <code>watch_tv</code> <code>off</code></div>
        </div>
      </div>
    </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._st=void 0,this._acts={},this._msg="",this._first=!1}}eb.styles=[tA,d`
      .cols {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        align-items: start;
      }
      @media (max-width: 800px) {
        .cols {
          grid-template-columns: 1fr;
        }
      }
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .t {
        font-size: 15px;
        font-weight: 600;
      }
      .s,
      .out {
        margin-top: 4px;
        font-size: 12px;
        color: var(--secondary-text-color);
        line-height: 1.5;
      }
      .hrow {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        margin-bottom: 6px;
      }
      .row {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 0;
        border-top: 0.5px solid rgba(255, 255, 255, 0.08);
        font-size: 14px;
      }
      .row.in {
        padding-left: 14px;
      }
      .nm {
        flex: 1;
      }
      .v {
        color: var(--secondary-text-color);
        font-size: 13px;
      }
      .dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #555;
        flex: none;
      }
      .dot.on {
        background: #3ec77e;
      }
      .dot.bad {
        background: #e0564b;
      }
      select {
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 8px;
        padding: 7px 10px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13px;
      }
      ol {
        margin: 8px 0 0;
        padding-left: 20px;
        font-size: 13px;
        line-height: 1.55;
        color: var(--secondary-text-color);
      }
      ol b {
        color: var(--primary-text-color);
      }
      a {
        color: #8fa0ff;
      }
      code {
        font-size: 12px;
        background: rgba(255, 255, 255, 0.06);
        padding: 1px 5px;
        border-radius: 5px;
      }
      .ids {
        margin-top: 10px;
      }
      .msg {
        margin-top: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
    `],t([tp({attribute:!1})],eb.prototype,"hass",void 0),t([tp({type:Boolean})],eb.prototype,"narrow",void 0),t([tu()],eb.prototype,"_st",void 0),t([tu()],eb.prototype,"_acts",void 0),t([tu()],eb.prototype,"_msg",void 0),eb=t([tc("proos-savant")],eb);let ef={loaded:"Connected",setup_retry:"Retrying",setup_error:"Setup failed",migration_error:"Setup failed",not_loaded:"Not loaded",setup_in_progress:"Connecting",disabled:"Disabled"},ey=[["light","Lighting"],["cover","Blinds"],["media_player","Media"],["climate","Climate"]];class ew extends tl{connectedCallback(){super.connectedCallback(),this._timer=window.setInterval(()=>this._load(),5e3)}disconnectedCallback(){super.disconnectedCallback(),this._timer&&window.clearInterval(this._timer)}willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="Control4 – ProOS"}async _load(){try{let t=await (0,t4.getConfigEntries)(this.hass,{domain:"control4"});this._entry=t[0]||null}catch(t){this._entry=null}}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname),e=this._entry,s=e?e.disabled_by?"disabled":e.state||"":"",i="loaded"===s,a=Object.values(this.hass.entities).filter(t=>"control4"===t.platform&&t.device_id),o=[...new Set(a.map(t=>t.device_id))].map(t=>this.hass.devices[t]).filter(Boolean),r=t=>a.filter(e=>e.device_id===t),n=0;a.forEach(t=>{let e=this.hass.states[t.entity_id],s=e?Date.parse(e.last_updated||e.last_changed||""):0;s>n&&(n=s)});let l=n?Math.round((Date.now()-n)/1e3):null,d=null==l?"—":l<60?l+" s ago":l<3600?Math.round(l/60)+" min ago":Math.round(l/3600)+" h ago",c=t=>t.name_by_user||t.name||"Device";return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Control4</h1>
          <div class="sub">Control4 Director devices in ProOS — read from the platform's own Control4 integration</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      <div class="cols">
        <div class="col">
          <div class="card">
            <div class="t">Director Link</div>
            <div class="s">Control4 · local polling</div>
            <div class="row"><span class="dot ${i?"on":e?"bad":""}"></span><span class="nm">Integration</span><span class="v">${void 0===e?"Reading…":e?ef[s]||s||"—":"Not added"}</span></div>
            <div class="row"><span class="dot ${i?"on":""}"></span><span class="nm">Controller</span><span class="v">${e&&e.title||"—"}</span></div>
            <div class="row"><span class="dot ${n&&Date.now()-n<36e5?"on":""}"></span><span class="nm">Last Update</span><span class="v">${d}</span></div>
          </div>
          <div class="card">
            <div class="t">Imported Devices</div>
            <div class="s">${o.length} device${1===o.length?"":"s"}</div>
            ${!o.length?B`<div class="s">No devices from the Director</div>`:K}
            ${[...ey.map(t=>t[1]),"Other"].map(t=>{let e=o.filter(e=>{let s,i;return s=r(e.id).map(t=>t.entity_id.split(".")[0]),((i=ey.find(([t])=>s.includes(t)))?i[1]:"Other")===t}).sort((t,e)=>c(t).localeCompare(c(e)));return e.length?B`<div class="s grp">${t} · ${e.length}</div>
                ${e.map(t=>{let e=r(t.id)[0],s=e&&this.hass.states[e.entity_id],i=t.area_id&&this.hass.areas[t.area_id]?.name||"";return B`<a class="row link" href=${`/config/proos-device/${t.id}`}
                    ><span class="nm">${c(t)}</span><span class="v">${i}${s?" · "+s.state:""}</span></a
                  >`})}`:K})}
          </div>
        </div>
        <div class="col">
          <div class="card">
            <div class="t">Overview</div>
            <ol>
              <li>Control4 Director devices imported into ProOS over the LAN (local polling).</li>
              <li>Lighting, blinds, room media and climate run from ProOS activities, Assist and dashboards.</li>
              <li>One-way for now: Control4 is not told ProOS activity state — the Control4 driver side is pending.</li>
            </ol>
          </div>
          <div class="card">
            <div class="t">Setup</div>
            <ol>
              <li><b>Add</b> — Integrations › Add › Control4: Director IP and the Control4 account.</li>
              <li><b>Place</b> — put each imported device in its ProOS room.</li>
              <li><b>Name</b> — rename to ProOS naming before voice use.</li>
              <li><b>Build</b> — add the devices to room activities.</li>
              <li><b>Driver (pending)</b> — ProOS → Control4 activity state needs the Control4 driver side.</li>
            </ol>
          </div>
        </div>
      </div>
    </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._entry=void 0,this._first=!1}}ew.styles=[tA,d`
      .cols {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        align-items: start;
      }
      @media (max-width: 800px) {
        .cols {
          grid-template-columns: 1fr;
        }
      }
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .t {
        font-size: 15px;
        font-weight: 600;
      }
      .s {
        margin-top: 4px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }
      .grp {
        margin-top: 12px;
        font-weight: 600;
      }
      .row {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 0;
        border-top: 0.5px solid rgba(255, 255, 255, 0.08);
        font-size: 14px;
        color: var(--primary-text-color);
        text-decoration: none;
      }
      .nm {
        flex: 1;
      }
      .v {
        color: var(--secondary-text-color);
        font-size: 13px;
      }
      .dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #555;
        flex: none;
      }
      .dot.on {
        background: #3ec77e;
      }
      .dot.bad {
        background: #e0564b;
      }
      ol {
        margin: 8px 0 0;
        padding-left: 20px;
        font-size: 13px;
        line-height: 1.55;
        color: var(--secondary-text-color);
      }
      ol b {
        color: var(--primary-text-color);
      }
    `],t([tp({attribute:!1})],ew.prototype,"hass",void 0),t([tp({type:Boolean})],ew.prototype,"narrow",void 0),t([tu()],ew.prototype,"_entry",void 0),ew=t([tc("proos-control4")],ew);let ex={light:"Lighting",cover:"Blinds",climate:"Climate",fan:"Fans & Switches",switch:"Fans & Switches",sensor:"Sensors & Contacts",binary_sensor:"Sensors & Contacts",scene:"Scenes"},e$=["Lighting","Blinds","Climate","Fans & Switches","Sensors & Contacts","Scenes","Other"],ek={light:"Light",fan:"Fan",switch:"Switch",cover:"Blind",climate:"Climate",sensor:"Sensor",binary_sensor:"Contact",scene:"Scene",leave:"Leave out"},eS=[["project","Project"],["rooms","Floors & Rooms"],["devices","Devices"],["create","Create"]];class eC extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._loadStatus())}updated(){document.title="KNX – ProOS"}async _get(t){let e=await this.hass.fetchWithAuth("/api/proos"+t,{cache:"no-store"}),s=await e.json().catch(()=>({}));if(!e.ok)throw Error(s.error||"error "+e.status);return s}async _post(t,e){try{let s=await this.hass.fetchWithAuth("/api/proos"+t,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(e||{})});return await s.json().catch(()=>({ok:!1,words:"error "+s.status}))}catch(t){return{ok:!1,words:"ProOS Core did not answer"}}}async _loadStatus(){try{this._st=await this._get("/knx/status")}catch(t){this._st={error:t.message}}}async _add(){this._busy="add";let t=await this._post("/knx/add");this._busy="",this._msg=t.words||(t.ok?"KNX added":"KNX not added"),this._loadStatus()}async _import(){let t=this._file;if(!t){this._msg="Choose the .knxproj first";return}let e=this.renderRoot.querySelector("#knx-pw")?.value||"";this._busy="import",this._msg="";let s=await new Promise(e=>{let s=new FileReader;s.onload=()=>e(String(s.result).split(",")[1]||""),s.onerror=()=>e(""),s.readAsDataURL(t)}),i=await this._post("/knx/import",{name:t.name,data:s,password:e});if(!i.ok){this._busy="",this._msg=i.words||"The project couldn’t be read.";return}await this._loadPlan("rooms")}async _loadPlan(t){let e;this._busy="plan";try{e=await this._get("/knx/plan")}catch(t){this._busy="",this._msg=t.message;return}let s={};(e.rooms||[]).forEach(t=>{let e=t.match||{};s[t.id]=e.area_id?{area_id:e.area_id}:{new:t.name,floor:t.floor}});let i={};(e.devices||[]).forEach(t=>{i[t.id]=t.existing&&t.existing.length?"leave":t.decide?"":t.platform}),this._plan=e,this._rooms=s,this._dev=i,this._busy="",this._step=t,this._tab="All",this._loadStatus()}_undecided(){return(this._plan&&this._plan.devices||[]).filter(t=>t.decide&&!this._dev[t.id])}async _create(){if(this._undecided().length){this._msg="Decide each amber device first",this._step="devices";return}if(!this._armCreate){this._armCreate=!0,setTimeout(()=>{this._armCreate=!1},5e3);return}this._armCreate=!1,this._busy="create";let t={};(this._plan.devices||[]).forEach(e=>{e.room&&(t[e.id]=e.room)});let e=await this._post("/knx/create",{rooms:this._rooms,devices:this._dev,room_of:t});this._busy="",this._done=e,this._step="done",this._loadStatus()}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname);return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>KNX</h1>
          <div class="sub">The integrator’s ETS project, read into rooms — nothing is programmed on the bus</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._msg?B`<div class="msg">${this._msg}</div>`:K} ${this._body()}
    </div>`}_card(t,e,s){return B`<div class="card"><div class="t">${t}</div>${e?B`<div class="s">${e}</div>`:K}${s}</div>`}_row(t,e,s){return B`<div class="row">${null!=t?B`<span class="dot ${t}"></span>`:K}<span class="nm">${e}</span><span class="v">${s}</span></div>`}_stp(){let t=eS.findIndex(t=>t[0]===this._step);return B`<div class="card stp">
      ${eS.map(([,e],s)=>B`<span class=${s<t?"d":s===t?"on":""}>${s<t?"✓ ":`${s+1} `}${e}</span>`)}
    </div>`}_knxDevs(){return[...new Set(Object.values(this.hass.entities).filter(t=>"knx"===t.platform&&t.device_id).map(t=>t.device_id))].map(t=>this.hass.devices[t]).filter(Boolean)}_body(){if("rooms"===this._step&&this._plan)return this._renderRooms();if("devices"===this._step&&this._plan)return this._renderDevices();if("create"===this._step&&this._plan)return this._renderCreate();if("done"===this._step){let t=this._done||{};return B`<div class="cols one">
        ${this._card(t.ok?"Created":"Created, with problems","",B`${this._row(t.ok?"on":"bad","Devices",String(t.devices||0))} ${this._row(null,"Rooms",`${t.rooms||0} new`)}
          ${this._row(null,"Floors",`${t.floors||0} new`)} ${(t.failed||[]).map(t=>this._row("bad",t.id,t.words))}
            <div class="row"><button class="btn small push" @click=${()=>{this._step="main"}}>Done</button></div>`)}
      </div>`}return this._renderMain()}_renderMain(){let t=this._st;if(!t)return B`<div class="card"><div class="s">Reading…</div></div>`;let e=t.entry,s=t.base||{},i=s.connection_info||{},a=s.project_info||null,o=this._knxDevs(),r={};return o.forEach(t=>{let e=Object.values(this.hass.entities).find(e=>e.device_id===t.id),s=ex[(e?.entity_id||"").split(".")[0]]||"Other";(r[s]=r[s]||[]).push(t)}),B`<div class="cols">
      <div class="col">
        ${t.error?this._card("KNX","",B`<div class="s">${t.error}</div>`):K}
        ${this._card("Bus Link",e?"Platform KNX connection":"Not added",!e?B`${this._row("","KNX","Not added")}
                <div class="row"><button class="btn small push" @click=${this._add}>${"add"===this._busy?"Adding…":"Add KNX"}</button></div>`:B`${this._row("loaded"===e.state?"on":"bad","Integration","loaded"===e.state?"Loaded":e.state||"—")}
              ${this._row(i.connected?"on":"","Interface",i.connected?`Connected \xb7 ${i.current_address||""}`:"Not connected — import works without it")}`)}
        ${e&&"loaded"===e.state?"project"===this._step?this._card("Import ETS Project","The export from ETS (Project › Export) — kept on this box only",B`<input type="file" id="knx-file" accept=".knxproj" hidden @change=${t=>{this._file=(t.target.files||[])[0]||null}} />
                  <div class="row">
                    <span class="nm">${this._file?`${this._file.name} \xb7 ${Math.round(this._file.size/1024)} KB`:"No file chosen"}</span>
                    <button class="btn quiet small" @click=${()=>this.renderRoot.querySelector("#knx-file")?.click()}>Choose File</button>
                  </div>
                  <div class="row"><span class="nm">Project password</span><input id="knx-pw" type="password" autocomplete="off" placeholder="If ETS protected it" /></div>
                  <div class="row">
                    <button class="btn quiet small push" @click=${()=>{this._step="main"}}>Cancel</button>
                    <button class="btn small" @click=${this._import}>${"import"===this._busy?"Reading…":"plan"===this._busy?"Reading suggestions…":"Read Project"}</button>
                  </div>`):this._card("ETS Project",a?`${a.name} \xb7 ${a.tool_version||"ETS"}${a.last_modified?" · "+String(a.last_modified).slice(0,10):""}`:"No project read yet",a?B`${this._row(null,"Imported devices",String(o.length))}
                      <div class="row"><span class="nm">Re-read after ETS changes</span><button class="btn quiet small" @click=${()=>{this._step="project"}}>Import Again</button></div>
                      <div class="row"><span class="nm">Review what the project suggests</span><button class="btn quiet small" @click=${()=>this._loadPlan("rooms")}>${"plan"===this._busy?"Reading…":"Review"}</button></div>`:B`<div class="row"><span class="nm">Read the integrator’s .knxproj</span><button class="btn small" @click=${()=>{this._step="project"}}>Import ETS Project</button></div>`):K}
        ${this._card("Imported Devices","By type · Health groups the same way",Object.keys(r).length?e$.filter(t=>r[t]).map(t=>{let e=r[t],s=e.filter(t=>!t.area_id).length;return this._row(null,t,B`${e.length}${s?B` · <span class="chip amber">${s} not placed</span>`:K}`)}):B`<div class="s">None yet</div>`)}
      </div>
      <div class="col">
        ${this._card("Overview","",B`<ol>
            <li>Reads the integrator’s ETS project; nothing is programmed on the bus.</li>
            <li>The platform suggests each light, blind, heating zone, sensor and scene; ProOS puts them in their rooms.</li>
            <li>Every device shows the evidence it came from; anything unclear waits for you.</li>
          </ol>`)}
        ${this._card("Setup","",B`<ol>
            <li><b>Import</b> — ETS 4/5/6 <code>.knxproj</code>, password if protected.</li>
            <li><b>Floors &amp; Rooms</b> — ETS floors and rooms matched to ProOS; you confirm each.</li>
            <li><b>Devices</b> — review by type; decide the amber ones.</li>
            <li><b>Create</b> — devices created in their rooms.</li>
            <li><b>Connect &amp; Prove</b> — the interface and each status read (needs the bus; later).</li>
          </ol>`)}
        ${this._card("Evidence","",B`<div class="row"><span class="chip green">Function</span><span class="v">ETS Function declared — created as declared</span></div>
            <div class="row"><span class="chip blue">Channel</span><span class="v">Actuator channel — created from the channel</span></div>
            <div class="row"><span class="chip amber">Decide</span><span class="v">More than one way to read it — you choose</span></div>`)}
        ${this._card("Limits","",B`<ul>
            <li>Never downloads or changes the KNX project — ETS owns it.</li>
            <li>No status address → Commanded Only; shows what was sent.</li>
            <li>One KNX connection per box.</li>
          </ul>`)}
      </div>
    </div>`}_renderRooms(){let t=this._plan,e=(t.areas||[]).slice().sort((t,e)=>String(t.name).localeCompare(String(e.name))),s={};(t.rooms||[]).forEach(t=>{(s[t.floor||""]=s[t.floor||""]||[]).push(t)});let i=(t,e)=>{this._rooms={...this._rooms,[t.id]:"__new"===e?{new:t.name,floor:t.floor}:"__none"===e?{}:{area_id:e}}},a=Object.values(this._rooms);return B`${this._stp()}
      <div class="cols">
        <div class="col">
          ${this._card("From ETS","Building › Floor › Room · matched by name, you confirm",Object.keys(s).length?Object.keys(s).map(a=>{let o=(t.rooms||[]).find(t=>(t.floor||"")===a);return B`${a?B`<div class="s grp">${a} ${o&&o.floor_id?B`<span class="chip">existing floor</span>`:B`<span class="chip green">→ new floor</span>`}</div>`:K}
                    ${s[a].map(t=>{let s=this._rooms[t.id]||{},a=t.match||{},o=s.area_id||(s.new?"__new":"__none");return B`<div class="row">
                        <span class="nm"
                          >${t.name} <span class="v">· ${t.devices} ${1===t.devices?"device":"devices"}</span>
                          ${"close"===a.how&&s.area_id===a.area_id?B`<span class="chip blue">close match</span>`:"exact"===a.how&&s.area_id===a.area_id?B`<span class="chip green">exact</span>`:K}</span
                        >
                        <select @change=${e=>i(t,e.target.value)}>
                          <option value="__new" ?selected=${"__new"===o}>New room “${t.name}”</option>
                          ${e.map(t=>B`<option value=${t.area_id} ?selected=${o===t.area_id}>${t.name}</option>`)}
                          <option value="__none" ?selected=${"__none"===o}>Leave unplaced</option>
                        </select>
                      </div>`})}`}):B`<div class="s">ETS places no device in a room — every device lands unplaced.</div>`)}
        </div>
        <div class="col">
          ${this._card("Summary","",B`${this._row(null,"Existing rooms used",String(a.filter(t=>t.area_id).length))}
            ${this._row(null,"New rooms",String(a.filter(t=>t.new).length))} ${this._row(null,"New floors",String((t.floors_new||[]).length))}
            ${this._row(null,"Devices ETS never placed",String(t.unplaced||0))}
              <div class="row"><span class="v">Nothing is created until step 4</span><button class="btn small push" @click=${()=>{this._step="devices"}}>Next: Devices</button></div>`)}
          ${this._card("How rooms are matched","",B`<ol>
              <li>Exact name first, then close names (“Living” ≈ Living Room). Blue is a suggestion; nothing is merged without you.</li>
              <li>ETS floors become ProOS floors.</li>
              <li>A device ETS never placed lands unplaced; by your rule it doesn’t show on dashboards until you place it.</li>
            </ol>`)}
        </div>
      </div>`}_renderDevices(){let t=this._plan,e=t.devices||[],s=e=>{let s=(t.rooms||[]).find(t=>t.id===e);if(!s)return"Unplaced";let i=this._rooms[e]||{};return i.area_id?(t.areas||[]).find(t=>t.area_id===i.area_id)?.name||s.name:i.new?s.name:"Unplaced"},i=["All",...Object.keys(t.counts||{}),"Decide"],a=e.filter(t=>"All"===this._tab||("Decide"===this._tab?t.decide:t.type===this._tab)),o=this._undecided().length;return B`${this._stp()}
      ${this._card("Devices",`${t.project||"Project"} \xb7 ${e.length} suggested by the platform`,B`<div class="seg wrap">
            ${i.map(t=>B`<button class=${t===this._tab?"on":""} @click=${()=>{this._tab=t}}>${t} <em>${"All"===t?e.length:"Decide"===t?e.filter(t=>t.decide).length:e.filter(e=>e.type===t).length}</em></button>`)}
          </div>
          ${a.length?a.map(t=>{let e="Function"===t.source?"green":"Channel"===t.source?"blue":"",i=t.existing&&t.existing.length?B`<span class="chip">Already created</span>`:t.decide?B`<div class="seg">
                          ${[...t.options,"leave"].map(e=>B`<button class=${this._dev[t.id]===e?"on":""} @click=${()=>{this._dev={...this._dev,[t.id]:e}}}>${ek[e]||e}</button>`)}
                        </div>`:B`<span class="v">${(t.addresses||[]).slice(0,3).join(" · ")}</span>`;return B`<div class="row dv">
                  <span class="nm">${t.name}<span class="v blk">${s(t.room)}${t.detail?" · "+t.detail:""}</span></span>
                  ${t.decide&&!this._dev[t.id]?B`<span class="chip amber">Decide</span>`:B`<span class="chip ${e}">${t.source||""}</span>`}
                  ${t.commanded_only?B`<span class="chip red">No status</span>`:K} ${i}
                </div>`}):B`<div class="s">Nothing here</div>`}
          <div class="row">
            <span class="v">${o?`${o} still to decide`:"All decided"}${e.some(t=>t.commanded_only)?" · “No status” devices are created Commanded Only":""}</span>
            <button class="btn quiet small push" @click=${()=>{this._step="rooms"}}>Back</button>
            <button class="btn small ${o?"dim":""}" @click=${()=>{o?this._tab="Decide":this._step="create"}}>Next: Create</button>
          </div>`)}`}_renderCreate(){let t=this._plan,e=t.devices||[],s=e.filter(t=>this._dev[t.id]&&"leave"!==this._dev[t.id]),i={};s.forEach(t=>{let e=ex[this._dev[t.id]]||"Other";i[e]=(i[e]||0)+1});let a=Object.values(this._rooms);return B`${this._stp()}
      <div class="cols">
        <div class="col">
          ${this._card("Will Create","",B`${this._row(null,"Floors",`${(t.floors_new||[]).filter(t=>a.some(e=>e.new&&e.floor===t)).length} new`)}
            ${this._row(null,"Rooms",`${a.filter(t=>t.new).length} new \xb7 ${a.filter(t=>t.area_id).length} existing`)}
            ${Object.keys(i).map(t=>this._row(null,t,String(i[t])))} ${this._row(null,"Left out",String(e.length-s.length))}
              <div class="row">
                <span class="v">Nothing on the bus is changed</span>
                <button class="btn quiet small push" @click=${()=>{this._step="devices"}}>Back</button>
                <button class="btn small" @click=${this._create}>
                  ${"create"===this._busy?"Creating…":this._armCreate?"Tap Again to Create":`Create ${s.length} Devices`}
                </button>
              </div>`)}
        </div>
        <div class="col">
          ${this._card("After Create","",B`<ol>
              <li>Each device appears in its room in Pro and on the dashboard, named as ETS names it.</li>
              <li>Until an interface is connected nothing reports a state; nothing is claimed.</li>
              <li>With the interface: each status address read once and shown — the proof step, with hardware.</li>
            </ol>`)}
        </div>
      </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._st=null,this._plan=null,this._step="main",this._rooms={},this._dev={},this._tab="All",this._busy="",this._msg="",this._done=null,this._file=null,this._armCreate=!1,this._first=!1}}eC.styles=[tA,d`
      .cols {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        align-items: start;
      }
      .cols.one {
        grid-template-columns: 1fr;
        max-width: 560px;
      }
      @media (max-width: 800px) {
        .cols {
          grid-template-columns: 1fr;
        }
      }
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .t {
        font-size: 15px;
        font-weight: 600;
      }
      .s {
        margin-top: 4px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }
      .grp {
        margin-top: 12px;
        font-weight: 600;
        display: flex;
        gap: 8px;
        align-items: center;
      }
      .row {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 0;
        border-top: 0.5px solid rgba(255, 255, 255, 0.08);
        font-size: 14px;
        flex-wrap: wrap;
      }
      .nm {
        flex: 1;
        min-width: 140px;
      }
      .v {
        color: var(--secondary-text-color);
        font-size: 13px;
      }
      .v.blk {
        display: block;
      }
      .push {
        margin-left: auto;
      }
      .dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #555;
        flex: none;
      }
      .dot.on {
        background: #3ec77e;
      }
      .dot.bad {
        background: #e0564b;
      }
      .chip.amber {
        color: #e3a23c;
      }
      .chip.blue {
        background: rgba(91, 108, 255, 0.22);
        color: #c3cbff;
      }
      .chip.red {
        color: #e0564b;
      }
      .btn.dim {
        opacity: 0.5;
      }
      select,
      input {
        background: rgba(255, 255, 255, 0.06);
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        border-radius: 8px;
        padding: 8px 10px;
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13px;
      }
      .seg {
        display: inline-flex;
        gap: 4px;
        background: rgba(255, 255, 255, 0.06);
        border-radius: 10px;
        padding: 3px;
      }
      .seg.wrap {
        flex-wrap: wrap;
        margin-top: 10px;
      }
      .seg button {
        border: 0;
        background: transparent;
        color: var(--secondary-text-color);
        font: inherit;
        font-size: 13px;
        padding: 6px 10px;
        border-radius: 8px;
        cursor: pointer;
      }
      .seg button.on {
        background: rgba(255, 255, 255, 0.16);
        color: var(--primary-text-color);
        font-weight: 600;
      }
      .seg em {
        font-style: normal;
        opacity: 0.6;
      }
      .stp {
        display: flex;
        gap: 18px;
        flex-wrap: wrap;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .stp .on {
        color: var(--primary-text-color);
        font-weight: 600;
      }
      .stp .d {
        color: #3ec77e;
      }
      ol,
      ul {
        margin: 8px 0 0;
        padding-left: 20px;
        font-size: 13px;
        line-height: 1.55;
        color: var(--secondary-text-color);
      }
      ol b {
        color: var(--primary-text-color);
      }
      code {
        font-size: 12px;
        background: rgba(255, 255, 255, 0.06);
        padding: 1px 5px;
        border-radius: 5px;
      }
      .msg {
        margin-top: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
    `],t([tp({attribute:!1})],eC.prototype,"hass",void 0),t([tp({type:Boolean})],eC.prototype,"narrow",void 0),t([tu()],eC.prototype,"_st",void 0),t([tu()],eC.prototype,"_plan",void 0),t([tu()],eC.prototype,"_step",void 0),t([tu()],eC.prototype,"_rooms",void 0),t([tu()],eC.prototype,"_dev",void 0),t([tu()],eC.prototype,"_tab",void 0),t([tu()],eC.prototype,"_busy",void 0),t([tu()],eC.prototype,"_msg",void 0),t([tu()],eC.prototype,"_done",void 0),t([tu()],eC.prototype,"_file",void 0),t([tu()],eC.prototype,"_armCreate",void 0),eC=t([tc("proos-knx")],eC);let eA={apple:"already in Apple Home",ubiquiti:"not a room speaker"},eO=["light","switch","lock","cover","climate","fan","media_player","alarm_control_panel","remote","camera"],eP=["light","lock","cover","climate","fan","alarm_control_panel"],eT=[["person","People","_smart_obj_person","binary_sensor."],["vehicle","Vehicles","_smart_obj_vehicle","binary_sensor."],["animal","Animals","_smart_obj_animal","binary_sensor."],["package","Packages","_package","event."]],eR=t=>!!(t&&/hass|home\s*assistant|^\s*bridge|\bbridge\b/i.test(t));class eH extends tl{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._loadStatus())}disconnectedCallback(){super.disconnectedCallback(),this._poll&&window.clearInterval(this._poll)}updated(){document.title="Apple Home – ProOS"}async _core(t,e){try{let s=await this.hass.fetchWithAuth("/api/proos"+t,void 0===e?{cache:"no-store"}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(e)});return[s.status,await s.json().catch(()=>({}))]}catch(t){return[0,null]}}_st(t){return this.hass.states[t]}_dev(t){return t.device_id&&this.hass.devices[t.device_id]||null}_areaOf(t){return t.area_id||this._dev(t)?.area_id||null}_niceName(t){if(t.startsWith("camera.")){let e=this._reg.find(e=>e.entity_id===t),s=e&&this._dev(e),i=s&&(s.name_by_user||s.name);if(i)return i}return this._st(t)?.attributes.friendly_name||t}_camDet(t){let e={doorbell:!1},s=this._reg.find(e=>e.entity_id===t);if(!s||!s.device_id)return e;let i=this._reg.filter(t=>t.device_id===s.device_id);return eT.forEach(([t,,s,a])=>{let o=i.find(t=>String(t.unique_id||"").endsWith(s)&&t.entity_id.startsWith(a)&&!t.disabled_by);o&&(e[t]=o.entity_id)}),e.doorbell=i.some(t=>t.entity_id.startsWith("event.")&&this._st(t.entity_id)?.attributes.device_class==="doorbell"),e}_needsOwn(t){let e=t.split(".")[0],s=this._st(t)?.attributes||{};return"camera"===e||"lock"===e||("media_player"===e?["tv","receiver","projector"].includes(s.device_class):"remote"===e&&!!(4&Number(s.supported_features||0)))}_hkType(t){let e=t.split(".")[0],s=this._st(t),i=s?.attributes||{},a=i.device_class,o=Number(i.supported_features||0);return"light"===e?"Light":"lock"===e?"Lock":"alarm_control_panel"===e?"Security System":"climate"===e?"Thermostat":"fan"===e?"Fan":"switch"===e?"outlet"===a?"Outlet":"Switch":"cover"===e?("garage"===a||"gate"===a)&&3&o?"Garage Door":"window"===a&&4&o?"Window":"door"===a&&4&o?"Door":"Window Covering":"media_player"===e?"receiver"===a?"Receiver":"tv"===a?"TV":"projector"===a?"Projector":"Speaker":"remote"===e?4&o?"TV Remote":null:"camera"===e?this._camDet(t).doorbell?"Doorbell":"Camera":null}_suppress(t){let e=String(this._dev(t)?.manufacturer||"").toLowerCase();return Object.keys(eA).find(t=>e.includes(t))||null}_bridgeable(){return this._reg.filter(t=>{let e=t.entity_id.split(".")[0];return!(t.disabled_by||this._garPieces.has(t.entity_id)||!eO.includes(e)||"media_player"===e&&this._suppress(t))&&!!this._hkType(t.entity_id)})}async _loadOwn(){let[t,e]=await this._core("/homekit/accessories");return this._own=200===t&&e&&e.items||[],this._own}async _findBridge(){try{let t=await this.hass.callWS({type:"config_entries/get",domain:"homekit"});await this._loadOwn();let e=new Set(this._own.map(t=>t.entry_id)),s=(t||[]).filter(t=>!e.has(t.entry_id)&&!String(t.title||"").startsWith("ProOS · "));return s.find(t=>"ProOS Apple Home"===t.title)||s[0]||null}catch(t){return null}}async _notes(){try{let t=await this.hass.callWS({type:"persistent_notification/get"});if(Array.isArray(t))return t;if(t&&"object"==typeof t)return Object.keys(t).map(e=>({notification_id:e,...t[e]||{}}))}catch(t){}return[]}_parse(t,e){for(let s of t||[]){let t=String(s?.notification_id||""),i=String(s?.title||""),a=String(s?.message||"");if(e?t!==e:!(/homekit\s*pairing/i.test(i)||/homekit/i.test(t)))continue;let o=(a.match(/(\d{3}-\d{2}-\d{3})/)||[])[1],r=(a.match(/set up\s+(.+?)\s+in the Home App/i)||[])[1];if(o)return{code:o,qr:(a.match(/data:image\/svg\+xml;base64,[A-Za-z0-9+/=]+/)||a.match(/\/api\/homekit\/pairingqr[^\s)"'\]]+/)||[])[0],name:r||""}}return null}async _pairingInfo(t=1){for(let e=0;e<t;e++){let s=this._parse(await this._notes(),this._bridge?.entry_id);if(s)return s;e<t-1&&await new Promise(t=>{setTimeout(t,1200)})}return null}async _pairedCounts(){let[t,e]=await this._core("/homekit/paired");return 200===t&&e&&e.paired||{}}_fill(t,e){let s={};return(t.data_schema||[]).forEach(t=>{e&&Object.prototype.hasOwnProperty.call(e,t.name)?s[t.name]=e[t.name]:null!=t.default&&(s[t.name]=t.default)}),s}async _walk(t,e,s){let i=await this.hass.callApi("POST","config/"+t,e),a=0;for(;i&&"form"===i.type&&a++<12;)i=await this.hass.callApi("POST",`config/${t}/${i.flow_id}`,this._fill(i,s));return i}async _readEnabled(t){let e="config_entries/options/flow",s=[],i=null;try{let a=await this.hass.callApi("POST","config/"+e,{handler:t});i=a?.flow_id;let o=0;for(;a&&"form"===a.type&&o++<12&&((a.data_schema||[]).forEach(t=>{"entities"===t.name&&Array.isArray(t.default)&&(s=t.default.slice())}),"include"!==a.step_id&&"exclude"!==a.step_id);)a=await this.hass.callApi("POST",`config/${e}/${a.flow_id}`,this._fill(a,{mode:"bridge",include_exclude_mode:"include"})),i=a?.flow_id||i}catch(t){}finally{i&&this.hass.callApi("DELETE",`config/${e}/${i}`).catch(()=>void 0)}return s}async _expose(t,e,s){let[i,a]=await this._core("/homekit/expose",{entry_id:t,entities:e,restart:s});return 404===i||0===i?{supported:!1,ok:!1,restarting:!1,error:""}:{supported:!0,ok:200===i&&!!a.ok,restarting:!!a.restarting,error:a.error}}async _applyFilter(t,e){if(e.length)try{let s=[...new Set(e.map(t=>t.split(".")[0]))],i=await this._walk("config_entries/options/flow",{handler:t},{mode:"bridge",include_exclude_mode:"include",domains:s,entities:e,devices:[]});if(i&&"create_entry"===i.type)return{restarting:!1}}catch(t){}let s=await this._expose(t,e,!0);if(!s.supported)throw Error("Apple Home could not be updated");if(!s.ok)throw Error(s.error||"expose failed");return{restarting:s.restarting}}async _brand(t){let[e,s]=await this._core("/homekit/brand",{entry_id:t||this._bridge?.entry_id});return 404===e||0===e?{supported:!1,ok:!1,restarting:!1,renamed:0,error:""}:{supported:!0,ok:200===e&&!!s.ok,renamed:s.renamed||0,restarting:!!s.restarting,error:s.error}}_startPoll(){if(this._restarting=!0,this._poll)return;let t=Date.now();this._poll=window.setInterval(async()=>{if(Date.now()-t>15e4||!this.isConnected){window.clearInterval(this._poll),this._poll=void 0;return}!this._busy&&this.hass.connected&&(await this._loadStatus(),this._bridge&&"loaded"===this._bridge.state&&(window.clearInterval(this._poll),this._poll=void 0))},3e3)}async _loadStatus(){this._restarting=!1;try{this._reg=await this.hass.callWS({type:"config/entity_registry/list"})}catch(t){}this._bridge=await this._findBridge(),this._bridge&&(await this._renderPairing(),await this._loadInventory(),await this._loadOwnCodes(),await this._loadPc())}async _renderPairing(t=3){this._pair={kind:"reading"};let e=await this._pairingInfo(t);if(e&&e.code&&eR(e.name)&&!this._brandTried){this._brandTried=!0,this._pair={kind:"restart"};let e=await this._brand();if(e.supported&&e.restarting)return void this._startPoll();if(e.supported&&e.ok&&!e.restarting)return void await this._renderPairing(t)}if(e&&e.code){this._pair={kind:"code",info:e};return}let s=this._bridge?(await this._pairedCounts())[this._bridge.entry_id]:void 0;if(s&&s>0){this._pair={kind:"paired",n:s};return}this._pair={kind:"none"}}async _regen(){if(!this._bridge)return;this._pair={kind:"regen"};try{await this.hass.callApi("POST",`config/config_entries/entry/${this._bridge.entry_id}/reload`)}catch(t){}await new Promise(t=>{setTimeout(t,2500)});let t=await this._pairingInfo(4);this._pair=t&&t.code?{kind:"code",info:t}:{kind:"stillnone"}}async _loadInventory(){let[t,e]=await this._core("/garage");200===t&&(this._garPieces=new Set(e.pieces||[]));let s=new Set;this._bridge&&(await this._readEnabled(this._bridge.entry_id)).forEach(t=>s.add(t)),s.delete("sensor.proos_homekit_none");let i=new Set(s);[...s].forEach(t=>{this._needsOwn(t)&&s.delete(t)}),await this._loadOwn(),this._own.forEach(t=>{t.entity_id&&s.add(t.entity_id)});let a=new Set(this._bridgeable().filter(t=>!!this._areaOf(t)).map(t=>t.entity_id));s.forEach(t=>{a.has(t)||s.delete(t)});let o={},r={};this._bridgeable().filter(t=>t.entity_id.startsWith("camera.")).forEach(t=>{let e=this._own.find(e=>e.entity_id===t.entity_id)||{},s=this._camDet(t.entity_id),a=e.alert_members||(e.linked_motion_sensor?[e.linked_motion_sensor]:[]);o[t.entity_id]=eT.map(t=>t[0]).filter(t=>s[t]&&a.includes(s[t]));let n=["person","vehicle","animal"].filter(t=>s[t]);r[t.entity_id]=!!n.length&&n.every(t=>i.has(s[t]))}),this._on=s,this._alerts=o,this._tiles=r,this._invRead=!0}async _loadOwnCodes(){let t=this._own.filter(t=>t.entity_id);if(!t.length){this._ownCodes={};return}let e=await this._notes();this._paired=await this._pairedCounts();let s={};t.forEach(t=>{s[t.entry_id]=this._parse(e,t.entry_id)}),this._ownCodes=s}async _regenOwn(t){try{await this.hass.callApi("POST",`config/config_entries/entry/${t}/reload`)}catch(t){}await new Promise(t=>{setTimeout(t,2500)}),await this._loadOwnCodes()}_pcCams(){return this._reg.filter(t=>t.entity_id.startsWith("camera.")&&"unifiprotect"===t.platform&&!t.disabled_by&&this._areaOf(t)).map(t=>({eid:t.entity_id,mac:String(t.unique_id||"").split("_")[0].toLowerCase(),name:this._niceName(t.entity_id)})).sort((t,e)=>t.name.localeCompare(e.name))}async _loadPc(){let[t,e]=await this._core("/homekit/cameras");if(this._pc=200===t?e:null,this._pc){this._pcOn=new Set(this._pc.cameras||[]),this._pcSv=new Set(this._pc.secure_video||[]);let t=await this._notes(),e={...this._ownCodes};this._pcCams().forEach(s=>{e["proos_cameras_"+s.mac]=this._parse(t,"proos_cameras_"+s.mac)}),this._ownCodes=e}}async _setup(){if(!this._busy){this._busy="setup",this._err="";try{let t=await this._walk("config_entries/flow",{handler:"homekit",show_advanced_options:!1},{include_domains:eP});if(!t||"create_entry"!==t.type)throw Error(t?.reason||"setup did not complete");let e=t.result?.entry_id;if(e||(e=(await this._findBridge())?.entry_id),e){try{await this.hass.callWS({type:"config_entries/update",entry_id:e,title:"ProOS Apple Home"})}catch(t){}if(!(await this._expose(e,[],!1)).supported)try{await this._applyFilter(e,[])}catch(t){}}let s=await this._brand(e);if(s.supported&&s.restarting)this._msg="Published. The home restarts once (about a minute).",this._startPoll();else{let t=e?await this._expose(e,[],!0):{supported:!1,restarting:!1};t.supported&&t.restarting?(this._msg="Published · restarting to apply",this._startPoll()):this._msg="Published to Apple Home"}}catch(t){this._err=`Couldn't publish to Apple Home: ${t?.message||"unknown error"}. It may need advanced setup.`}finally{this._busy="",this._restarting||await this._loadStatus()}}}async _brandNow(){this._busy="brand";let t=await this._brand();if(this._busy="",!t.supported){this._msg="Update ProOS Core to enable one-tap rename";return}if(t.error){this._msg=t.error;return}t.restarting?(this._pair={kind:"restart"},this._msg="Restarting to apply ProOS branding…",this._startPoll()):(this._msg=t.renamed?"Renamed to ProOS":"Already ProOS",this._renderPairing())}async _save(){if(!this._bridge||this._busy)return;let t=[...this._on],e=t.filter(t=>this._needsOwn(t)),s={},i=[];e.filter(t=>t.startsWith("camera.")).forEach(t=>{let e=this._camDet(t);s[t]=(this._alerts[t]||[]).filter(t=>e[t]).map(t=>e[t]),this._tiles[t]&&["person","vehicle","animal"].forEach(t=>e[t]&&i.push(e[t]))});let a=t.filter(t=>!this._needsOwn(t)).concat(i);this._busy="save";try{let t={restarting:!1};if(a.length&&(t=await this._applyFilter(this._bridge.entry_id,a)),t.restarting)this._msg="Apple Home is restarting · press Update Apple Home again afterwards for TVs and locks";else{let[i,o]=await this._core("/homekit/accessories",{entities:e,restart:!0,bridge_clear:a.length?void 0:this._bridge.entry_id,alerts:s,names:Object.fromEntries(e.map(t=>[t,this._niceName(t)]))});404!==i&&0!==i||a.length||(t=await this._applyFilter(this._bridge.entry_id,a));let r=Object.keys(o&&o.errors||{}).filter(t=>t.indexOf(".")>0);r.length&&(this._msg="Couldn't add "+r.map(t=>this._niceName(t)).join(", ")+" to Apple Home"),o&&o.restarting&&(t={restarting:!0})}t.restarting?(this._msg=a.length?`Publishing ${a.length} to Apple Home \xb7 the home restarts (about a minute)`:"Apple Home cleared · the home restarts (about a minute)",this._startPoll()):this._msg.startsWith("Couldn't")||(this._msg=`Apple Home updated \xb7 ${a.length} published`)}catch(t){this._msg="Couldn't update Apple Home"}finally{this._busy="",this._restarting||await this._loadInventory()}}async _savePc(){let t=[...this._pcOn],e=[...this._pcSv].filter(e=>t.includes(e));this._busy="pc";let[s,i]=await this._core("/homekit/cameras",{cameras:t,secure_video:e});this._busy="",200!==s?this._msg="Couldn't update ProOS Cameras · "+String(i&&i.error||s).slice(0,80):this._msg=i.installing?"Installing ProOS Cameras · a few minutes":`ProOS Cameras updated \xb7 ${t.length} camera${1===t.length?"":"s"}`,setTimeout(()=>this._loadPc(),4e3)}async _remove(){if(this._bridge){if(!this._armRemove){this._armRemove=!0,setTimeout(()=>{this._armRemove=!1},5e3);return}this._armRemove=!1;try{await this.hass.callApi("DELETE",`config/config_entries/entry/${this._bridge.entry_id}`),this._msg="Removed from Apple Home"}catch(t){this._msg="Couldn't remove"}this._bridge=null,this._loadStatus()}}_toggle(t,e,s){let i=new Set(this[t]);s??!i.has(e)?i.add(e):i.delete(e),this[t]=i}_chip(t,e){let s=this._camDet(t),i=(this._alerts[t]||[]).slice();i="any"===e?[]:i.includes(e)?i.filter(t=>t!==e):("package"===e?[]:i.filter(t=>"package"!==t)).concat([e]),this._alerts={...this._alerts,[t]:i.filter(t=>s[t])}}_qr(t){let e=t?.qr;return e?e.startsWith("data:image/")?e:this.hass.hassUrl(e):""}render(){if(!this.hass)return K;let t=(0,tP.proSectionTabs)(window.location.pathname),e=this._bridge,s=e&&"loaded"===e.state;return B`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Apple Home</h1>
          <div class="sub">This home's lights, locks, climate and cameras in the Apple Home app — through the platform's own HomeKit bridge</div>
        </div>
      </div>
      ${t&&t.length?B`<div class="tabs">${t.map(t=>B`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:K}
      ${this._msg?B`<div class="msg">${this._msg}</div>`:K}

      ${this._step(1,"Publish to Apple Home",void 0===e?"":e?this._restarting?"Restarting":"Published":"Not published",void 0===e?"":e?"ok":"warn",B`${void 0===e?B`<div class="s">Checking…</div>`:!e?B`<div class="rowline"><span class="nm">Apple Home <span class="chip cert">CERTIFIED</span><span class="s blk">Not published yet</span></span><span class="dot amber"></span></div>
                <button class="btn" @click=${this._setup}>${"setup"===this._busy?"Publishing…":"Publish to Apple Home"}</button>
                ${this._err?B`<div class="err">${this._err}</div>`:K}`:B`<div class="rowline">
                <span class="nm">Apple Home <span class="chip cert">CERTIFIED</span><span class="s blk">${s?"Published · this home is on Apple Home":`Published \xb7 ${e.state||""}`}</span></span>
                <span class="dot ${s?"on":"amber"}"></span>
              </div>`}`)}
      ${this._step(2,"Pair This Home",!e?"Locked":this._pairPill(),!e?"":this._pair?.kind==="paired"||this._pair?.kind==="stillnone"?"ok":"warn",e?this._renderPair():B`<div class="s">Publish first.</div>`)}
      ${this._step(3,"Devices & Rooms",!e?"Locked":this._invRead?this._on.size?`${this._on.size} on`:"none on":"","",e?this._renderInv():B`<div class="s">Publish first.</div>`,e?B`<button class="btn quiet small" @click=${()=>this._loadInventory()}>Refresh</button>`:K)}
      ${e?B`<div class="card">
            <div class="t">Remove from Apple Home</div>
            <div class="s">Takes the bridge away — every device leaves the Apple Home app.</div>
            <button class="btn quiet small top8 ${this._armRemove?"red":""}" @click=${this._remove}>${this._armRemove?"Tap Again to Remove":"Remove"}</button>
          </div>`:K}
    </div>`}_pairPill(){switch(this._pair?.kind){case"code":return eR(this._pair.info?.name)?"Rename first":"Ready to pair";case"paired":case"stillnone":return"Paired";case"restart":return"Naming";case"none":return"No code";default:return""}}_step(t,e,s,i,a,o=K){return B`<div class="card">
      <div class="shead"><span class="num">${t}</span><span class="t">${e}</span>${o}<span class="pill ${i}">${s}</span></div>
      ${a}
    </div>`}_renderPair(){let t=this._pair,e=K;if(t&&"reading"!==t.kind)if("restart"===t.kind)e=B`<div class="s">The home restarts once (about a minute). Same pairing code.</div>`;else if("regen"===t.kind)e=B`<div class="s">Restarting the bridge and reading the code…</div>`;else if("code"===t.kind&&t.info){let s=this._qr(t.info);e=B`<div class="s">
          On the resident's iPhone or iPad: open the <b>Home</b> app → <b>+</b> → <b>Add Accessory</b> → <b>More options…</b>, pick this home, then
          enter the code below. Apple will warn it's an “uncertified accessory” — that's expected for a software bridge; tap <b>Add Anyway</b>.
        </div>
        <div class="code">${t.info.code}</div>
        ${s?B`<div class="qr"><img src=${s} alt="Pairing QR code" /></div>`:K}
        ${eR(t.info.name)?B`<div class="warnbox">
              This bridge still needs its <b>ProOS</b> name set <b>before pairing</b> — renaming after pairing forces a re-pair. One tap; the home restarts
              once (about a minute):
              <div><button class="btn small top8" @click=${this._brandNow}>${"brand"===this._busy?"Applying…":"Set the ProOS Name"}</button></div>
            </div>`:K}`}else e="paired"===t.kind?B`<div class="s">
        This home is paired to Apple Home — ${t.n} Apple ${1===t.n?"pairing":"pairings"} on record. To add someone else, invite them to the home
        from the Apple Home app — they do not need a code.
      </div>`:"stillnone"===t.kind?B`<div class="s">
        Still no code — this home looks like it's already paired to Apple Home. To pair another device, open the Apple Home app, remove this home's
        accessory, then tap Show Pairing Code again.
      </div>`:B`<div class="s">
          No pairing code is in memory right now — Apple Home holds it there, so it clears after a restart or a settings change. If you haven't paired
          this home yet, regenerate it below.
        </div>
        <button class="btn small top8" @click=${this._regen}>Show Pairing Code</button>`;else e=B`<div class="s">Reading pairing code…</div>`;let s=this._own.filter(t=>t.entity_id),i=this._pc?this._pcCams():[],a=new Set(this._own.map(t=>t.entity_id)),o=this._pc,r=o?o.installing?"Installing — the box is building it, a few minutes":o.error?"Last attempt: "+o.error:o.installed?"started"===o.state?"Running · version "+(o.version||""):"Installed · "+(o.state||"stopped"):"Not installed yet — switch a camera on and Update":"";return B`${e}
      ${s.length?B`<div class="sec">Paired On Their Own</div>
            ${s.map(t=>{let e=this._ownCodes[t.entry_id],s=this._qr(e),i=this._paired[t.entry_id];return B`<div class="rowline">
                <span class="nm"
                  >${this._niceName(t.entity_id)}<span class="s blk"
                    >${e?.code?B`Code <b>${e.code}</b>`:i>0?"Paired":0===i?"Not paired yet — tap Show Code":"No code in memory — paired, or tap Show Code"}</span
                  >${s?B`<img class="qrs" src=${s} alt="Pairing QR code" />`:K}</span
                >
                ${e?.code||i>0?K:B`<button class="btn quiet small" @click=${()=>this._regenOwn(t.entry_id)}>Show Code</button>`}
              </div>`})}`:K}
      ${o&&i.length?B`<div class="sec">ProOS Cameras</div>
            <div class="s">
              ProOS publishes these UniFi cameras to Apple Home itself — live view, motion, and the doorbell with its ring and two-way talk. Switch on
              <b>Secure Video</b> for recording to iCloud and People, Vehicles, Animals and Packages alerts in the Home app; it needs the camera set to H.265
              in UniFi Protect (Super Encoding or Enhanced Encoding). Each camera is added in the Home app with its own code; changing Secure Video means
              adding it again.
            </div>
            <div class="s">${r}</div>
            ${i.map(t=>{let e=this._ownCodes["proos_cameras_"+t.mac],s=this._pcOn.has(t.eid),i=s&&this._pcSv.has(t.eid),r=this._qr(e);return B`<div class="rowline">
                <span class="nm"
                  >${t.name}<span class="s blk"
                    >${s?B`${e?.code?B`Code <b>${e.code}</b>`:"started"===o.state?"Paired":"Code shows once it is running"}${i?" · Secure Video":""}`:"Off"}</span
                  >
                  ${s&&r?B`<img class="qrs" src=${r} alt="Pairing QR code" />`:K}
                  ${s?B`<div><button class="pchip ${i?"on":""}" @click=${()=>this._toggle("_pcSv",t.eid)}>Secure Video</button></div>`:K}
                  ${s&&a.has(t.eid)?B`<span class="s blk amber">Also switched on in the list below — switch that one off so it is not in Apple Home twice</span>`:K}
                </span>
                <button class="sw ${s?"on":""}" role="switch" aria-checked=${s} @click=${()=>this._toggle("_pcOn",t.eid)}><span></span></button>
              </div>`})}
            <button class="btn small top8" @click=${this._savePc}>${"pc"===this._busy?"Updating…":"Update ProOS Cameras"}</button>`:K}`}_renderInv(){if(!this._invRead)return B`<div class="s">Reading devices…</div>`;let t=t=>(t.labels||[]).includes("dashboard_system"),e=this._bridgeable().filter(t=>!!this._areaOf(t)),s={};e.forEach(t=>{let e=this._areaOf(t);(s[e]=s[e]||[]).push(t)});let i=Object.values(this.hass.areas).sort((t,e)=>String(t.name).localeCompare(String(e.name))),a=[...i.filter(e=>!t(e)),...i.filter(e=>t(e))].filter(t=>s[t.area_id]);if(!a.length)return B`<div class="s">Nothing publishable yet</div>`;let o=this._q.trim().toLowerCase(),r=a.map(t=>{let e=s[t.area_id].slice().sort((t,e)=>this._niceName(t.entity_id).localeCompare(this._niceName(e.entity_id))),i=!!o&&String(t.name).toLowerCase().includes(o),a=e.filter(e=>!o||i||`${this._niceName(e.entity_id)} ${this._hkType(e.entity_id)} ${t.name}`.toLowerCase().includes(o));return{a:t,arr:e,shown:a,open:o?a.length>0:this._open.has(t.area_id)}}),n=r.some(t=>t.shown.length);return B`<div class="s">
        Nothing is exposed unless it's switched on here. Each item shows the kind of accessory it becomes in Apple Home. Switches, speakers, TVs and the
        Services area are off by default — turn on only what this home should control from Apple. Use the search box to jump to a room or device.
      </div>
      <div class="s dim">
        Rooms live on Apple's side, not ours — a bridge can't create or move Apple Home rooms. But when you add this bridge in the Home app it walks every
        accessory one at a time and lets you <b>create a new room or pick an existing one</b> for each; the list here is grouped by your ProOS rooms to
        make that match obvious.
      </div>
      <input
        class="search"
        type="search"
        placeholder="Search devices, rooms or types…"
        .value=${this._q}
        @input=${t=>{this._q=t.target.value}}
      />
      ${o&&!n?B`<div class="s">No matches.</div>`:K}
      ${r.map(({a:e,arr:s,shown:i,open:a})=>{if(o&&!i.length)return K;let r=s.filter(t=>this._on.has(t.entity_id)).length;return B`<div class="room">
          <div class="rhead" @click=${()=>{let t=new Set(this._open);t.has(e.area_id)?t.delete(e.area_id):t.add(e.area_id),this._open=t}}>
            <span class="nm"
              ><span class="chev ${a?"open":""}">▶</span>${e.name} <span class="s">${r}/${s.length}</span>
              ${t(e)?B`<span class="s blk amber">Infrastructure &amp; alarm outputs — leave off unless intentionally exposing.</span>`:K}</span
            >
            <button class="lnk" @click=${t=>{t.stopPropagation(),i.forEach(t=>this._toggle("_on",t.entity_id,!0))}}>All</button> ·
            <button class="lnk" @click=${t=>{t.stopPropagation(),i.forEach(t=>this._toggle("_on",t.entity_id,!1))}}>None</button>
          </div>
          ${a?i.map(t=>{let e=t.entity_id,s=this._on.has(e),i=e.startsWith("cover.")&&!this._st(e)?.attributes.device_class;return B`<div class="rowline">
                  <span class="nm"
                    >${this._niceName(e)}<span class="s blk">Appears as ${this._hkType(e)}${this._needsOwn(e)?" · Paired On Its Own":""}</span>
                    ${i?B`<span class="s blk amber">No type set — Apple Home shows a blind.</span>`:K}
                    ${e.startsWith("camera.")?this._camBlock(e):K}</span
                  >
                  <button class="sw ${s?"on":""}" role="switch" aria-checked=${s} @click=${()=>this._toggle("_on",e)}><span></span></button>
                </div>`}):K}
        </div>`})}
      <button class="btn top8" @click=${this._save}>${"save"===this._busy?"Updating…":"Update Apple Home"}</button>`}_camBlock(t){let e=this._camDet(t),s=eT.filter(t=>e[t[0]]);if(!s.length)return e.doorbell?B`<span class="s blk">Rings in the Home app with the picture</span>`:K;let i=this._alerts[t]||[],a=["person","vehicle","animal"].filter(t=>e[t]);return B`<div class="cam">
      <span class="s blk">Alert On${e.doorbell?" · the doorbell rings by itself":""}</span>
      <button class="pchip ${!i.length?"on":""}" @click=${()=>this._chip(t,"any")}>Any Motion</button>
      ${s.map(([e,s])=>B`<button class="pchip ${i.includes(e)?"on":""}" @click=${()=>this._chip(t,e)}>${s}</button>`)}
      ${a.length?B`<div><button class="pchip ${this._tiles[t]?"on":""}" @click=${()=>{this._tiles={...this._tiles,[t]:!this._tiles[t]}}}>Detection Tiles</button></div>`:K}
    </div>`}_assist(){(0,tm.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._bridge=void 0,this._pair=null,this._own=[],this._ownCodes={},this._paired={},this._pc=null,this._pcOn=new Set,this._pcSv=new Set,this._on=new Set,this._alerts={},this._tiles={},this._open=new Set,this._q="",this._invRead=!1,this._busy="",this._msg="",this._err="",this._armRemove=!1,this._restarting=!1,this._reg=[],this._garPieces=new Set,this._brandTried=!1,this._first=!1}}eH.styles=[tA,d`
      .card {
        margin-top: 12px;
        padding: 14px 16px;
        border-radius: 14px;
        background: var(--card-background-color);
      }
      .shead {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 8px;
      }
      .num {
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.1);
        display: grid;
        place-items: center;
        font-size: 13px;
        font-weight: 600;
      }
      .t {
        font-size: 15px;
        font-weight: 600;
        flex: 1;
      }
      .pill {
        font-size: 11px;
        padding: 3px 10px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.08);
        color: var(--secondary-text-color);
      }
      .pill.ok {
        background: rgba(62, 199, 126, 0.16);
        color: #3ec77e;
      }
      .pill.warn {
        background: rgba(227, 162, 60, 0.16);
        color: #e3a23c;
      }
      .s {
        font-size: 12px;
        color: var(--secondary-text-color);
        line-height: 1.5;
        margin-top: 4px;
      }
      .s.blk {
        display: block;
      }
      .s b {
        color: var(--primary-text-color);
      }
      .dim {
        opacity: 0.7;
      }
      .amber {
        color: #e3a23c !important;
      }
      .sec {
        margin-top: 16px;
        font-size: 12px;
        letter-spacing: 0.4px;
        text-transform: uppercase;
        color: var(--secondary-text-color);
      }
      .rowline {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 0;
        border-top: 0.5px solid rgba(255, 255, 255, 0.08);
        font-size: 14px;
      }
      .nm {
        flex: 1;
        min-width: 0;
      }
      .dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #555;
      }
      .dot.on {
        background: #3ec77e;
      }
      .dot.amber {
        background: #f5a623;
      }
      .chip.cert {
        margin-left: 8px;
        background: rgba(33, 57, 240, 0.25);
        color: #aab6ff;
      }
      .err {
        color: #e17055;
        font-size: 13px;
        margin-top: 12px;
      }
      .top8 {
        margin-top: 10px;
      }
      .btn.red {
        background: #b4362c;
      }
      .code {
        margin-top: 14px;
        text-align: center;
        font-size: 30px;
        font-weight: 600;
        letter-spacing: 3px;
      }
      .qr {
        text-align: center;
        margin-top: 14px;
      }
      .qr img {
        width: 180px;
        height: 180px;
        border-radius: 14px;
        background: #fff;
        padding: 10px;
      }
      .qrs {
        display: block;
        width: 120px;
        height: 120px;
        border-radius: 10px;
        background: #fff;
        padding: 6px;
        margin-top: 8px;
      }
      .warnbox {
        margin-top: 14px;
        border-left: 2px solid rgba(245, 166, 35, 0.5);
        padding-left: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
      .search {
        width: 100%;
        box-sizing: border-box;
        margin: 10px 0 4px;
        padding: 10px 12px;
        border-radius: 10px;
        border: 0.5px solid rgba(255, 255, 255, 0.12);
        background: rgba(255, 255, 255, 0.06);
        color: var(--primary-text-color);
        font: inherit;
        font-size: 13px;
      }
      .room {
        margin-top: 8px;
      }
      .rhead {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 10px 0;
        cursor: pointer;
        font-weight: 500;
        color: var(--secondary-text-color);
      }
      .rhead .nm {
        color: var(--primary-text-color);
      }
      .chev {
        display: inline-block;
        font-size: 10px;
        margin-right: 7px;
        transition: transform 0.15s;
      }
      .chev.open {
        transform: rotate(90deg);
      }
      .lnk {
        border: 0;
        background: none;
        color: #8fa0ff;
        font: inherit;
        font-size: 13px;
        cursor: pointer;
      }
      .sw {
        flex: none;
        width: 46px;
        height: 28px;
        border-radius: 14px;
        border: 0;
        background: rgba(255, 255, 255, 0.16);
        position: relative;
        cursor: pointer;
      }
      .sw span {
        position: absolute;
        top: 3px;
        left: 3px;
        width: 22px;
        height: 22px;
        border-radius: 50%;
        background: #fff;
        transition: left 0.15s;
      }
      .sw.on {
        background: #3ec77e;
      }
      .sw.on span {
        left: 21px;
      }
      .cam {
        margin-top: 6px;
      }
      .pchip {
        margin: 6px 6px 0 0;
        padding: 5px 10px;
        border-radius: 999px;
        border: 0.5px solid rgba(255, 255, 255, 0.2);
        background: transparent;
        color: var(--secondary-text-color);
        font: inherit;
        font-size: 11px;
        cursor: pointer;
      }
      .pchip.on {
        background: var(--primary-text-color);
        color: #000;
      }
      .msg {
        margin-top: 12px;
        font-size: 13px;
        color: var(--secondary-text-color);
      }
    `],t([tp({attribute:!1})],eH.prototype,"hass",void 0),t([tp({type:Boolean})],eH.prototype,"narrow",void 0),t([tu()],eH.prototype,"_bridge",void 0),t([tu()],eH.prototype,"_pair",void 0),t([tu()],eH.prototype,"_own",void 0),t([tu()],eH.prototype,"_ownCodes",void 0),t([tu()],eH.prototype,"_paired",void 0),t([tu()],eH.prototype,"_pc",void 0),t([tu()],eH.prototype,"_pcOn",void 0),t([tu()],eH.prototype,"_pcSv",void 0),t([tu()],eH.prototype,"_on",void 0),t([tu()],eH.prototype,"_alerts",void 0),t([tu()],eH.prototype,"_tiles",void 0),t([tu()],eH.prototype,"_open",void 0),t([tu()],eH.prototype,"_q",void 0),t([tu()],eH.prototype,"_invRead",void 0),t([tu()],eH.prototype,"_busy",void 0),t([tu()],eH.prototype,"_msg",void 0),t([tu()],eH.prototype,"_err",void 0),t([tu()],eH.prototype,"_armRemove",void 0),t([tu()],eH.prototype,"_restarting",void 0),eH=t([tc("proos-apple-home")],eH)})();