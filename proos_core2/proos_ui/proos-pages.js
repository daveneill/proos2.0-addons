(()=>{"use strict";function t(t,e,s,i){var a,o=arguments.length,n=o<3?e:null===i?i=Object.getOwnPropertyDescriptor(e,s):i;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,s,i);else for(var r=t.length-1;r>=0;r--)(a=t[r])&&(n=(o<3?a(n):o>3?a(e,s,n):a(e,s))||n);return o>3&&n&&Object.defineProperty(e,s,n),n}var e="M12,2L1,21H23M12,6L19.53,19H4.47M11,10V14H13V10M11,16V18H13V16",s="M6,22H18L12,16M21,3H3A2,2 0 0,0 1,5V17A2,2 0 0,0 3,19H7V17H3V5H21V17H17V19H21A2,2 0 0,0 23,17V5A2,2 0 0,0 21,3Z",i="M8.59,16.58L13.17,12L8.59,7.41L10,6L16,12L10,18L8.59,16.58Z",a="M21 9V7C21 5.35 19.65 4 18 4H14C13.23 4 12.53 4.3 12 4.78C11.47 4.3 10.77 4 10 4H6C4.35 4 3 5.35 3 7V9C1.35 9 0 10.35 0 12V17C0 18.65 1.35 20 3 20V22H5V20H19V22H21V20C22.65 20 24 18.65 24 17V12C24 10.35 22.65 9 21 9M14 6H18C18.55 6 19 6.45 19 7V9.78C18.39 10.33 18 11.12 18 12V14H13V7C13 6.45 13.45 6 14 6M5 7C5 6.45 5.45 6 6 6H10C10.55 6 11 6.45 11 7V14H6V12C6 11.12 5.61 10.33 5 9.78V7M22 17C22 17.55 21.55 18 21 18H3C2.45 18 2 17.55 2 17V12C2 11.45 2.45 11 3 11S4 11.45 4 12V16H20V12C20 11.45 20.45 11 21 11S22 11.45 22 12V17Z",o="M12,12A3,3 0 0,0 9,15A3,3 0 0,0 12,18A3,3 0 0,0 15,15A3,3 0 0,0 12,12M12,20A5,5 0 0,1 7,15A5,5 0 0,1 12,10A5,5 0 0,1 17,15A5,5 0 0,1 12,20M12,4A2,2 0 0,1 14,6A2,2 0 0,1 12,8C10.89,8 10,7.1 10,6C10,4.89 10.89,4 12,4M17,2H7C5.89,2 5,2.89 5,4V20A2,2 0 0,0 7,22H17A2,2 0 0,0 19,20V4C19,2.89 18.1,2 17,2Z",n="M21,17H3V5H21M21,3H3A2,2 0 0,0 1,5V17A2,2 0 0,0 3,19H8V21H16V19H21A2,2 0 0,0 23,17V5A2,2 0 0,0 21,3Z";let r=globalThis,l=r.ShadowRoot&&(void 0===r.ShadyCSS||r.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,d=Symbol(),h=new WeakMap;class c{constructor(t,e,s){if(this._$cssResult$=!0,s!==d)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(l&&void 0===t){let s=void 0!==e&&1===e.length;s&&(t=h.get(e)),void 0===t&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&h.set(e,t))}return t}toString(){return this.cssText}}let p=(t,...e)=>new c(1===t.length?t[0]:e.reduce((e,s,i)=>e+(t=>{if(!0===t._$cssResult$)return t.cssText;if("number"==typeof t)return t;throw Error("Value passed to 'css' function must be a 'css' function result: "+t+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(s)+t[i+1],t[0]),t,d),v=l?t=>t:t=>t instanceof CSSStyleSheet?(t=>{let e,s="";for(let e of t.cssRules)s+=e.cssText;return new c("string"==typeof(e=s)?e:e+"",void 0,d)})(t):t,{is:u,defineProperty:g,getOwnPropertyDescriptor:m,getOwnPropertyNames:_,getOwnPropertySymbols:f,getPrototypeOf:b}=Object,y=globalThis,x=y.trustedTypes,w=x?x.emptyScript:"",$=y.reactiveElementPolyfillSupport,k={toAttribute(t,e){switch(e){case Boolean:t=t?w:null;break;case Object:case Array:t=null==t?t:JSON.stringify(t)}return t},fromAttribute(t,e){let s=t;switch(e){case Boolean:s=null!==t;break;case Number:s=null===t?null:Number(t);break;case Object:case Array:try{s=JSON.parse(t)}catch(t){s=null}}return s}},C=(t,e)=>!u(t,e),A={attribute:!0,type:String,converter:k,reflect:!1,useDefault:!1,hasChanged:C};Symbol.metadata??=Symbol("metadata"),y.litPropertyMetadata??=new WeakMap;class S extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=A){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);void 0!==i&&g(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:a}=m(this.prototype,t)??{get(){return this[e]},set(t){this[e]=t}};return{get:i,set(e){let o=i?.call(this);a?.call(this,e),this.requestUpdate(t,o,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??A}static _$Ei(){if(this.hasOwnProperty("elementProperties"))return;let t=b(this);t.finalize(),void 0!==t.l&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty("finalized"))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty("properties")){let t=this.properties;for(let e of[..._(t),...f(t)])this.createProperty(e,t[e])}let t=this[Symbol.metadata];if(null!==t){let e=litPropertyMetadata.get(t);if(void 0!==e)for(let[t,s]of e)this.elementProperties.set(t,s)}for(let[t,e]of(this._$Eh=new Map,this.elementProperties)){let s=this._$Eu(t,e);void 0!==s&&this._$Eh.set(s,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t))for(let s of new Set(t.flat(1/0).reverse()))e.unshift(v(s));else void 0!==t&&e.push(v(t));return e}static _$Eu(t,e){let s=e.attribute;return!1===s?void 0:"string"==typeof s?s:"string"==typeof t?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),void 0!==this.renderRoot&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map;for(let e of this.constructor.elementProperties.keys())this.hasOwnProperty(e)&&(t.set(e,this[e]),delete this[e]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((t,e)=>{if(l)t.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(let s of e){let e=document.createElement("style"),i=r.litNonce;void 0!==i&&e.setAttribute("nonce",i),e.textContent=s.cssText,t.appendChild(e)}})(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(void 0!==i&&!0===s.reflect){let a=(void 0!==s.converter?.toAttribute?s.converter:k).toAttribute(e,s.type);this._$Em=t,null==a?this.removeAttribute(i):this.setAttribute(i,a),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(void 0!==i&&this._$Em!==i){let t=s.getPropertyOptions(i),a="function"==typeof t.converter?{fromAttribute:t.converter}:void 0!==t.converter?.fromAttribute?t.converter:k;this._$Em=i;let o=a.fromAttribute(e,t.type);this[i]=o??this._$Ej?.get(i)??o,this._$Em=null}}requestUpdate(t,e,s,i=!1,a){if(void 0!==t){let o=this.constructor;if(!1===i&&(a=this[t]),!(((s??=o.getPropertyOptions(t)).hasChanged??C)(a,e)||s.useDefault&&s.reflect&&a===this._$Ej?.get(t)&&!this.hasAttribute(o._$Eu(t,s))))return;this.C(t,e,s)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:a},o){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,o??e??this[t]),!0!==a||void 0!==o)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),!0===i&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}let t=this.scheduleUpdate();return null!=t&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[t,e]of this._$Ep)this[t]=e;this._$Ep=void 0}let t=this.constructor.elementProperties;if(t.size>0)for(let[e,s]of t){let{wrapped:t}=s,i=this[e];!0!==t||this._$AL.has(e)||void 0===i||this.C(e,void 0,s,i)}}let t=!1,e=this._$AL;try{(t=this.shouldUpdate(e))?(this.willUpdate(e),this._$EO?.forEach(t=>t.hostUpdate?.()),this.update(e)):this._$EM()}catch(e){throw t=!1,this._$EM(),e}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(t){}firstUpdated(t){}}S.elementStyles=[],S.shadowRootOptions={mode:"open"},S.elementProperties=new Map,S.finalized=new Map,$?.({ReactiveElement:S}),(y.reactiveElementVersions??=[]).push("2.1.2");let O=globalThis,H=t=>t,R=O.trustedTypes,V=R?R.createPolicy("lit-html",{createHTML:t=>t}):void 0,E="$lit$",P=`lit$${Math.random().toFixed(9).slice(2)}$`,T="?"+P,z=`<${T}>`,L=document,M=()=>L.createComment(""),D=t=>null===t||"object"!=typeof t&&"function"!=typeof t,j=Array.isArray,I="[ 	\n\f\r]",N=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,U=/--\x3e/g,W=/>/g,B=RegExp(`>|${I}(?:([^\\s"'>=/]+)(${I}*=${I}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),q=/'/g,F=/"/g,K=/^(?:script|style|textarea|title)$/i,Z=(t,...e)=>({_$litType$:1,strings:t,values:e}),G=Symbol.for("lit-noChange"),Y=Symbol.for("lit-nothing"),J=new WeakMap,Q=L.createTreeWalker(L,129);function X(t,e){if(!j(t)||!t.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==V?V.createHTML(e):e}class tt{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let a=0,o=0,n=t.length-1,r=this.parts,[l,d]=((t,e)=>{let s=t.length-1,i=[],a,o=2===e?"<svg>":3===e?"<math>":"",n=N;for(let e=0;e<s;e++){let s=t[e],r,l,d=-1,h=0;for(;h<s.length&&(n.lastIndex=h,null!==(l=n.exec(s)));)h=n.lastIndex,n===N?"!--"===l[1]?n=U:void 0!==l[1]?n=W:void 0!==l[2]?(K.test(l[2])&&(a=RegExp("</"+l[2],"g")),n=B):void 0!==l[3]&&(n=B):n===B?">"===l[0]?(n=a??N,d=-1):void 0===l[1]?d=-2:(d=n.lastIndex-l[2].length,r=l[1],n=void 0===l[3]?B:'"'===l[3]?F:q):n===F||n===q?n=B:n===U||n===W?n=N:(n=B,a=void 0);let c=n===B&&t[e+1].startsWith("/>")?" ":"";o+=n===N?s+z:d>=0?(i.push(r),s.slice(0,d)+E+s.slice(d)+P+c):s+P+(-2===d?e:c)}return[X(t,o+(t[s]||"<?>")+(2===e?"</svg>":3===e?"</math>":"")),i]})(t,e);if(this.el=tt.createElement(l,s),Q.currentNode=this.el.content,2===e||3===e){let t=this.el.content.firstChild;t.replaceWith(...t.childNodes)}for(;null!==(i=Q.nextNode())&&r.length<n;){if(1===i.nodeType){if(i.hasAttributes())for(let t of i.getAttributeNames())if(t.endsWith(E)){let e=d[o++],s=i.getAttribute(t).split(P),n=/([.?@])?(.*)/.exec(e);r.push({type:1,index:a,name:n[2],strings:s,ctor:"."===n[1]?to:"?"===n[1]?tn:"@"===n[1]?tr:ta}),i.removeAttribute(t)}else t.startsWith(P)&&(r.push({type:6,index:a}),i.removeAttribute(t));if(K.test(i.tagName)){let t=i.textContent.split(P),e=t.length-1;if(e>0){i.textContent=R?R.emptyScript:"";for(let s=0;s<e;s++)i.append(t[s],M()),Q.nextNode(),r.push({type:2,index:++a});i.append(t[e],M())}}}else if(8===i.nodeType)if(i.data===T)r.push({type:2,index:a});else{let t=-1;for(;-1!==(t=i.data.indexOf(P,t+1));)r.push({type:7,index:a}),t+=P.length-1}a++}}static createElement(t,e){let s=L.createElement("template");return s.innerHTML=t,s}}function te(t,e,s=t,i){if(e===G)return e;let a=void 0!==i?s._$Co?.[i]:s._$Cl,o=D(e)?void 0:e._$litDirective$;return a?.constructor!==o&&(a?._$AO?.(!1),void 0===o?a=void 0:(a=new o(t))._$AT(t,s,i),void 0!==i?(s._$Co??=[])[i]=a:s._$Cl=a),void 0!==a&&(e=te(t,a._$AS(t,e.values),a,i)),e}class ts{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??L).importNode(e,!0);Q.currentNode=i;let a=Q.nextNode(),o=0,n=0,r=s[0];for(;void 0!==r;){if(o===r.index){let e;2===r.type?e=new ti(a,a.nextSibling,this,t):1===r.type?e=new r.ctor(a,r.name,r.strings,this,t):6===r.type&&(e=new tl(a,this,t)),this._$AV.push(e),r=s[++n]}o!==r?.index&&(a=Q.nextNode(),o++)}return Q.currentNode=L,i}p(t){let e=0;for(let s of this._$AV)void 0!==s&&(void 0!==s.strings?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}}class ti{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=Y,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return void 0!==e&&11===t?.nodeType&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){let s;D(t=te(this,t,e))?t===Y||null==t||""===t?(this._$AH!==Y&&this._$AR(),this._$AH=Y):t!==this._$AH&&t!==G&&this._(t):void 0!==t._$litType$?this.$(t):void 0!==t.nodeType?this.T(t):j(s=t)||"function"==typeof s?.[Symbol.iterator]?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==Y&&D(this._$AH)?this._$AA.nextSibling.data=t:this.T(L.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i="number"==typeof s?this._$AC(t):(void 0===s.el&&(s.el=tt.createElement(X(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let t=new ts(i,this),s=t.u(this.options);t.p(e),this.T(s),this._$AH=t}}_$AC(t){let e=J.get(t.strings);return void 0===e&&J.set(t.strings,e=new tt(t)),e}k(t){j(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let a of t)i===e.length?e.push(s=new ti(this.O(M()),this.O(M()),this,this.options)):s=e[i],s._$AI(a),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let e=H(t).nextSibling;H(t).remove(),t=e}}setConnected(t){void 0===this._$AM&&(this._$Cv=t,this._$AP?.(t))}}class ta{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,a){this.type=1,this._$AH=Y,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=a,s.length>2||""!==s[0]||""!==s[1]?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=Y}_$AI(t,e=this,s,i){let a=this.strings,o=!1;if(void 0===a)(o=!D(t=te(this,t,e,0))||t!==this._$AH&&t!==G)&&(this._$AH=t);else{let i,n,r=t;for(t=a[0],i=0;i<a.length-1;i++)(n=te(this,r[s+i],e,i))===G&&(n=this._$AH[i]),o||=!D(n)||n!==this._$AH[i],n===Y?t=Y:t!==Y&&(t+=(n??"")+a[i+1]),this._$AH[i]=n}o&&!i&&this.j(t)}j(t){t===Y?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}}class to extends ta{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===Y?void 0:t}}class tn extends ta{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==Y)}}class tr extends ta{constructor(t,e,s,i,a){super(t,e,s,i,a),this.type=5}_$AI(t,e=this){if((t=te(this,t,e,0)??Y)===G)return;let s=this._$AH,i=t===Y&&s!==Y||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,a=t!==Y&&(s===Y||i);i&&this.element.removeEventListener(this.name,this,s),a&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}}class tl{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){te(this,t)}}let td=O.litHtmlPolyfillSupport;td?.(tt,ti),(O.litHtmlVersions??=[]).push("3.3.3");let th=globalThis;class tc extends S{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=((t,e,s)=>{let i=s?.renderBefore??e,a=i._$litPart$;if(void 0===a){let t=s?.renderBefore??null;i._$litPart$=a=new ti(e.insertBefore(M(),t),t,void 0,s??{})}return a._$AI(t),a})(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return G}}tc._$litElement$=!0,tc.finalized=!0,th.litElementHydrateSupport?.({LitElement:tc});let tp=th.litElementPolyfillSupport;tp?.({LitElement:tc}),(th.litElementVersions??=[]).push("4.2.2");let tv=t=>(e,s)=>{void 0!==s?s.addInitializer(()=>{customElements.define(t,e)}):customElements.define(t,e)},tu={attribute:!0,type:String,converter:k,reflect:!1,hasChanged:C};function tg(t){return(e,s)=>{let i;return"object"==typeof s?((t=tu,e,s)=>{let{kind:i,metadata:a}=s,o=globalThis.litPropertyMetadata.get(a);if(void 0===o&&globalThis.litPropertyMetadata.set(a,o=new Map),"setter"===i&&((t=Object.create(t)).wrapped=!0),o.set(s.name,t),"accessor"===i){let{name:i}=s;return{set(s){let a=e.get.call(this);e.set.call(this,s),this.requestUpdate(i,a,t,!0,s)},init(e){return void 0!==e&&this.C(i,void 0,t,e),e}}}if("setter"===i){let{name:i}=s;return function(s){let a=this[i];e.call(this,s),this.requestUpdate(i,a,t,!0,s)}}throw Error("Unsupported decorator location: "+i)})(t,e,s):(i=e.hasOwnProperty(s),e.constructor.createProperty(s,t),i?Object.getOwnPropertyDescriptor(e,s):void 0)}}function tm(t){return tg({...t,state:!0,attribute:!1})}let t_=(t,e,s)=>(s.configurable=!0,s.enumerable=!0,Reflect.decorate&&"object"!=typeof e&&Object.defineProperty(t,e,s),s);function tf(t,e){return(s,i,a)=>{let o=e=>e.renderRoot?.querySelector(t)??null;if(e){let t,{get:e,set:n}="object"==typeof i?s:a??(t=Symbol(),{get(){return this[t]},set(e){this[t]=e}});return t_(s,i,{get(){let t=e.call(this);return void 0===t&&(null!==(t=o(this))||this.hasUpdated)&&n.call(this,t),t}})}return t_(s,i,{get(){return o(this)}})}}window.__proosKit["components/ha-icon"],window.__proosKit["components/ha-svg-icon"];let tb=window.__proosKit["dialogs/voice-command-dialog/show-ha-voice-command-dialog"],ty=window.__proosKit["panels/config/areas/show-dialog-area-registry-detail"],tx=window.__proosKit["data/area/area_registry"],tw=window.__proosKit["common/areas/areas-floor-hierarchy"],t$=window.__proosKit["panels/config/areas/show-dialog-areas-floors-order"],tk=window.__proosKit["common/config/can_show_page"],tC=window.__proosKit["panels/config/config-sections"];class tA extends tc{firstUpdated(){this.hass.fetchWithAuth("/api/proos/rooms/photos").then(t=>t.ok?t.json():null).then(t=>{t&&(this._cat={catalog:t.catalog||[],default:"string"==typeof t.default?t.default:""})}).catch(()=>void 0)}_photo(t,e){if(e)return e;if(!this._cat)return null;let s=String(t||"").toLowerCase().replace(/[^a-z0-9 ]+/g," ");for(let t of this._cat.catalog)for(let e of t.keywords||[])if(e&&s.includes(e))return t.url;return this._cat.default||null}_rooms(){let{areas:t,devices:e,entities:s,states:i}=this.hass,a=(0,tw.getAreasOrder)((0,tw.getAreasFloorHierarchy)(Object.values(this.hass.floors||{}),Object.values(t))),o={};for(let e of Object.values(t))o[e.area_id]={id:e.area_id,name:e.name,picture:e.picture,icon:e.icon,devices:0,line:"",lit:0,site:Array.isArray(e.labels)&&e.labels.includes("dashboard_system")};for(let t of Object.values(e))t.area_id&&o[t.area_id]&&!t.disabled_by&&"service"!==t.entry_type&&o[t.area_id].devices++;for(let t of Object.values(s)){if(t.hidden||t.entity_category)continue;let s=t.area_id??(t.device_id?e[t.device_id]?.area_id:void 0),a=s?o[s]:void 0,n=i[t.entity_id];if(!a||!n)continue;let r=t.entity_id.split(".")[0];"light"===r&&"on"===n.state&&a.lit++,"media_player"!==r||["off","unavailable","unknown","standby"].includes(n.state)||a.media&&"playing"!==n.state||(a.media=this.hass.formatEntityState(n))}return Object.values(o).map(t=>({...t,line:t.lit?1===t.lit?"Lights On":`${t.lit} Lights On`:t.media||"Off"})).sort((t,e)=>a.indexOf(t.id)-a.indexOf(e.id))}updated(){document.title="Areas – ProOS"}connectedCallback(){super.connectedCallback(),fetch("/proos_ui/menu.json",{cache:"no-store"}).then(t=>t.ok?t.json():null).then(t=>{let e=[];for(let s of t&&t.sections||[])for(let t of s.subs||[])t&&t.hide&&e.push(...[t.href,...t.match||[]].filter(t=>"string"==typeof t&&t.length>1));this._hidden=e}).catch(()=>void 0)}render(){if(!this.hass)return Y;let t=this._rooms(),e=t.find(t=>t.site),s=t.filter(t=>!t.site),i=s.reduce((t,e)=>t+e.devices,0),o=e?e.picture:null;return Z`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>
          ${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}
        </button>
      </div>
      <div class="titlerow">
        <div>
          <h1>Areas</h1>
          <div class="sub">${s.length} rooms · ${i} devices</div>
        </div>
        <button class="add" @click=${this._addRoom}>
          <ha-svg-icon .path=${"M19,13H13V19H11V13H5V11H11V5H13V11H19V13Z"}></ha-svg-icon> Add Room
        </button>
      </div>
      <div class="tabs">
        ${tC.configSections.areas.filter(t=>(0,tk.canShowPage)(this.hass,t)&&!this._hidden.some(e=>t.path===e||t.path.startsWith(e+"/"))).map(t=>Z`<a class=${"/config/areas"===t.path?"on":""} href=${t.path}
                >${"/config/areas"===t.path?"Rooms":t.translationKey?this.hass.localize(t.translationKey):t.name}</a
              >`)}
        ${""}
        <a href="#" @click=${this._proOrder}>Floors and Order</a>
      </div>
      ${e?Z`<a class="tile hero" href=${`/config/areas/area/${e.id}`}>
            ${o?Z`<img class="pic" src=${o} alt="" />`:Z`<span class="noimg"><ha-svg-icon .path=${a}></ha-svg-icon></span>`}
            <span class="shade"></span>
            <span class="badge">${e.devices} ${1===e.devices?"device":"devices"}</span>
            <span class="label"
              ><span class="n">${e.name}</span
              ><span class="s">The whole house · ${"Off"===e.line?"Idle":e.line}</span></span
            >
          </a>`:Y}
      <div class="head">Rooms</div>
      <div class="grid">
        ${s.map(t=>Z`<a class="tile" href=${`/config/areas/area/${t.id}`}>
            ${this._photo(t.name,t.picture)?Z`<img class="pic" src=${this._photo(t.name,t.picture)} alt="" />`:Z`<span class="noimg"
                  >${t.icon?Z`<ha-icon .icon=${t.icon}></ha-icon>`:Z`<ha-svg-icon .path=${a}></ha-svg-icon>`}</span
                >`}
            <span class="shade"></span>
            <span class="badge">${t.devices} ${1===t.devices?"device":"devices"}</span>
            <span class="label"><span class="n">${t.name}</span><span class="s">${t.line}</span></span>
          </a>`)}
      </div>
    </div>`}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}_addRoom(){(0,ty.showAreaRegistryDetailDialog)(this,{createEntry:async t=>{await (0,tx.createAreaRegistryEntry)(this.hass,t)}})}constructor(...t){super(...t),this.narrow=!1,this._cat=null,this._hidden=[],this._proOrder=t=>{t.preventDefault(),(0,t$.showAreasFloorsOrderDialog)(this,{})}}}tA.styles=p`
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

  `,t([tg({attribute:!1})],tA.prototype,"hass",void 0),t([tg({type:Boolean})],tA.prototype,"narrow",void 0),t([tm()],tA.prototype,"_cat",void 0),t([tm()],tA.prototype,"_hidden",void 0),tA=t([tv("proos-areas")],tA);let tS=window.__proosKit["common/navigate"],tO=window.__proosKit["data/repairs"],tH=window.__proosKit["data/update"],tR=p`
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
`;class tV extends tc{connectedCallback(){super.connectedCallback(),this._subscribe()}willUpdate(){this._subscribe()}_subscribe(){this.hass&&!this._unsub&&(this._unsub=Promise.resolve((0,tO.subscribeRepairsIssueRegistry)(this.hass.connection,t=>{this._issues=t.issues.filter(t=>!t.ignored),this.hass.loadBackendTranslation("issues",[...new Set(this._issues.map(t=>t.domain))])})))}disconnectedCallback(){super.disconnectedCallback(),this._unsub?.then(t=>t()),this._unsub=void 0}_isSite(t){let e=this.hass.areas[t];return!!e&&Array.isArray(e.labels)&&e.labels.includes("dashboard_system")}_rooms(){let{areas:t,entities:e,devices:s,states:i}=this.hass,a={};for(let e of Object.values(t))this._isSite(e.area_id)||(a[e.area_id]={id:e.area_id,name:e.name,lit:0,playing:!1,line:""});let o={};for(let t of Object.values(e)){if(t.hidden||t.entity_category)continue;let e=t.area_id??(t.device_id?s[t.device_id]?.area_id:void 0),n=e?a[e]:void 0,r=i[t.entity_id];if(!n||!r)continue;let l=t.entity_id.split(".")[0];if("light"===l&&"on"===r.state&&n.lit++,"media_player"===l&&"playing"===r.state){n.playing=!0;let t=r.attributes.media_title;o[n.id]=t?`Playing \xb7 ${t}`:"Playing"}}for(let t of Object.values(a)){let e=[];o[t.id]&&e.push(o[t.id]),t.lit&&e.push(1===t.lit?"Lights On":`${t.lit} Lights On`),t.line=e.join(" · ")}return Object.values(a)}_sitePicture(){let t=Object.values(this.hass.areas).find(t=>this._isSite(t.area_id));return t?.picture||null}_core(){let t=Object.keys(this.hass.states).find(t=>t.startsWith("update.proos_core"));return t?this.hass.states[t]:void 0}_issueTitle(t){return this.hass.localize(`component.${t.issue_domain||t.domain}.issues.${t.translation_key}.title`,t.translation_placeholders||void 0)||t.issue_id}updated(){document.title="Home – ProOS"}render(){if(!this.hass)return Y;let t=this._rooms(),s=t.filter(t=>t.line).sort((t,e)=>t.name.localeCompare(e.name)),a=s.length,o=s.filter(t=>!t.playing).length,n=this._core(),r=n?.attributes.installed_version,l=[...n&&(0,tH.updateCanInstall)(n)?[{title:"ProOS Core update available",text:`${n.attributes.installed_version??""} → ${n.attributes.latest_version??""}`,action:"Update",go:"/config/updates"}]:[],...this._issues.map(t=>({title:this._issueTitle(t),text:"critical"===t.severity?"Critical":"error"===t.severity?"Error":"Warning",action:t.is_fixable?"Fix":"Open",go:"/config/repairs"}))],d=this._sitePicture(),h=[`${t.length} ${1===t.length?"room":"rooms"}`,r?`ProOS Core ${r}`:""].filter(Boolean).join(" · "),c=this._issues.length;return Z`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>
          ${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}
        </button>
      </div>
      <div class="hero">
        ${d?Z`<img src=${d} alt="" />`:Z`<div class="nopic"></div>`}
        <div class="shade"></div>
        <div class="herotext">
          <div class="name">${this.hass.config.location_name}</div>
          <div class="hs">${h}</div>
        </div>
      </div>
      <a class="status ${c?"warn":"ok"}" href="/config/repairs">
        <span class="ricon ${c?"amber":"green"}"
          ><ha-svg-icon .path=${c?e:"M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z"}></ha-svg-icon
        ></span>
        <span class="rtext">
          ${c?Z`<span class="rname">${1===c?"1 repair needs attention":`${c} repairs need attention`}</span>
                <span class="rline wrap">${this._issues.slice(0,3).map(t=>this._issueTitle(t)).join(" · ")}</span>`:Z`<span class="rname">System<span class="sep"></span><span class="val">Normal</span></span>`}
        </span>
      </a>
      <div class="stats">
        <a class="tile" href="/config/areas/dashboard"><div class="v">${t.length}</div><div class="l">Rooms</div></a>
        <div class="tile"><div class="v">${a}</div><div class="l">Rooms Active</div></div>
        <div class="tile"><div class="v">${o}</div><div class="l">Rooms Lit</div></div>
      </div>
      ${s.length||l.length?Z`<div class=${s.length&&l.length?"cols":"one"}>
            ${s.length?Z`<div>
                  <div class="head"><span>On Now</span><a href="/config/areas/dashboard">All Rooms</a></div>
                  <div class="list">
                    ${s.map(t=>Z`<a class="row" href=${`/config/areas/area/${t.id}`}>
                        <span class="ricon ${t.playing?"blue":"lit"}"
                          ><ha-svg-icon .path=${t.playing?"M8,5.14V19.14L19,12.14L8,5.14Z":"M12,2A7,7 0 0,1 19,9C19,11.38 17.81,13.47 16,14.74V17A1,1 0 0,1 15,18H9A1,1 0 0,1 8,17V14.74C6.19,13.47 5,11.38 5,9A7,7 0 0,1 12,2M9,21V20H15V21A1,1 0 0,1 14,22H10A1,1 0 0,1 9,21M12,4A5,5 0 0,0 7,9C7,11.05 8.23,12.81 10,13.58V16H14V13.58C15.77,12.81 17,11.05 17,9A5,5 0 0,0 12,4Z"}></ha-svg-icon
                        ></span>
                        <span class="rtext"><span class="rname">${t.name}</span><span class="rline">${t.line}</span></span>
                        <ha-svg-icon class="chev" .path=${i}></ha-svg-icon>
                      </a>`)}
                  </div>
                </div>`:Y}
            ${l.length?Z`<div>
                  <div class="head"><span>Needs Attention</span><a href="/config/repairs">Open Repairs</a></div>
                  <div class="list">
                    ${l.map(t=>Z`<a class="row" href=${t.go}>
                        <span class="ricon amber"><ha-svg-icon .path=${e}></ha-svg-icon></span>
                        <span class="rtext"><span class="rname">${t.title}</span><span class="rline">${t.text}</span></span>
                        <button class="btn small" @click=${e=>this._go(e,t.go)}>${t.action}</button>
                      </a>`)}
                  </div>
                </div>`:Y}
          </div>`:Y}
    </div>`}_go(t,e){t.preventDefault(),t.stopPropagation(),(0,tS.navigate)(e)}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._issues=[]}}tV.styles=[tR,p`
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
    `],t([tg({attribute:!1})],tV.prototype,"hass",void 0),t([tg({type:Boolean})],tV.prototype,"narrow",void 0),t([tm()],tV.prototype,"_issues",void 0),tV=t([tv("proos-home")],tV);let tE=window.__proosKit["resources/proos/proos-menu-rules"],tP=["home","lights","climate","access","security","irrigation","cameras","media","music","scenes"],tT=[[null,"Panel's Own"],[30,"30 Sec"],[60,"1 Min"],[120,"2 Min"],[300,"5 Min"],[0,"Never"]];class tz extends tc{connectedCallback(){super.connectedCallback(),this._timer=window.setInterval(()=>this._refresh(),5e3)}disconnectedCallback(){super.disconnectedCallback(),this._timer&&window.clearInterval(this._timer)}willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load(!0))}updated(){document.title="Screens – ProOS"}async _core(t,e){let s=await this.hass.fetchWithAuth(`/api/proos/${t}`,{method:void 0===e?"GET":"POST",headers:{"Content-Type":"application/json"},body:void 0===e?void 0:JSON.stringify(e)}),i=await s.json().catch(()=>({}));if(!s.ok||i&&i.error)throw Error(i&&i.error||`ProOS Core answered ${s.status}`);return i}async _load(t){await Promise.all([this._loadPanels(t),this._loadRemotes(),this._refresh()]),this._read=!0}async _loadPanels(t){try{let e=await this._core("layouts?summary=1"),s={};Object.entries(e&&e.screens||{}).forEach(([t,e])=>{"wall"===e.kind&&(s[t]=e)}),this._panels=s,t&&Object.keys(s).forEach(t=>s[t].shot&&this._shot(t))}catch(t){}}async _shot(t){let e;try{let s=await this.hass.fetchWithAuth(`/api/proos/panels/shot?screen=${encodeURIComponent(t)}`),i=s.headers.get("content-type")||"";if(s.ok&&i.startsWith("image/"))e={url:URL.createObjectURL(await s.blob()),at:new Date};else{let t=await s.json().catch(()=>({}));e={why:t.why||t.error||"No picture came back"}}}catch(t){e={why:"ProOS Core did not answer"}}let s=this._shots[t];s?.url&&URL.revokeObjectURL(s.url),this._shots={...this._shots,[t]:e}}async _loadRemotes(){try{let t=await this._core("remotes");this._remotes=t.remotes||[],this._waiting=t.waiting||[]}catch(t){}}async _refresh(){if(this.hass){try{let t=await this._core("dashboard/clients");this._clients=(t.clients||[]).filter(t=>"box-kiosk"!==t.device),this._ver=t.version||0,this._seenEver=t.seen_ever||0}catch(t){}this._waiting.length&&this._loadRemotes()}}_area(t){return t&&this.hass.areas[t]?.name||""}_online(t){return null!=t.seen_ago&&t.seen_ago<150}_seen(t){if(this._online(t))return"Online";if(null==t.seen_ago)return"Not seen since ProOS Core started";let e=Math.round(t.seen_ago/60);return`Last seen ${e<60?`${e} min`:`${Math.round(e/60)} h`} ago`}_time(t){try{return t?t.toLocaleTimeString([],{hour:"numeric",minute:"2-digit"}):""}catch(t){return""}}_pic(t,e=!1){let s=this._shots[t],i=this._panels[t];return Z`<div class="pic ${e?"big":""}">
      ${s?.url?Z`<img src=${s.url} alt="" /><span class="at">${this._time(s.at)}</span>`:Z`<span class="nopic">${i?.shot?s?.why?s.why:"Taking a picture…":"No picture from this panel"}</span>`}
    </div>`}_say(t){this._note=t,window.setTimeout(()=>{this._note===t&&(this._note="")},4e3)}async _post(t){try{return await this._core("layouts",t)}catch(t){return this._say(t.message||"Could not save"),null}}async _micToRoom(t,e){if(t&&e)try{let s=await this.hass.callWS({type:"config/entity_registry/get",entity_id:t});s?.device_id&&await this.hass.callWS({type:"config/device_registry/update",device_id:s.device_id,area_id:e})}catch(t){}}async _set(t,e){let s=this._sel,i=this._panels[s]?.settings||{};await this._post({screen:s,settings:{[t]:e}})&&("home_room"===t&&e&&i.mic&&await this._micToRoom(i.mic,e),"mic"===t&&e&&i.home_room&&await this._micToRoom(e,i.home_room),await this._loadPanels(!1),this._say("rooms"===t||"rest"===t?"Saved — the panel picks it up within a minute":"Saved"))}async _rename(){let t=this.shadowRoot?.getElementById("wp-name")?.value.trim();t&&this._sel&&await this._post({rename:!0,screen:this._sel,name:t})&&(await this._loadPanels(!1),this._say("Renamed"))}async _forget(){if(!this._forgetArm){this._forgetArm=!0;return}await this._post({forget:!0,screen:this._sel})&&(this._forgetArm=!1,this._sel=null,await this._loadPanels(!1),this._say("Panel forgotten"))}async _accept(t){try{await this._core("remotes",{accept:t}),this._say("Accepted — the remote signs in within a few seconds"),this._loadRemotes()}catch(t){this._say(t.message||"Could not accept")}}async _cmd(t,e=""){try{await this.hass.callService("input_text","set_value",{value:`${t}|${e}|${Date.now()}`},{entity_id:"input_text.proos_dashboard_cmd"}),this._say("Sent to the dashboards")}catch(t){this._say("Could not send")}}async _publish(){let t=0;try{t=(await this._core("dashboard/publish",{})).version||0}catch(t){this._say(`Dashboards not updated — ${t.message}`);return}try{await this.hass.callService("input_text","set_value",{value:`dashupdate|${t}|${Date.now()}`},{entity_id:"input_text.proos_dashboard_cmd"})}catch(t){}this._say(`Updating dashboards to v${t}`),this._refresh()}render(){return this.hass?this._sel?this._renderPanel(this._sel):this._renderList():Y}_tabs(){let t=(0,tE.proSectionTabs)(window.location.pathname);return t&&t.length?Z`<div class="tabs">${t.map(t=>Z`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:Y}_renderList(){let t=Object.keys(this._panels).sort((t,e)=>!!this._online(this._panels[e])-!!this._online(this._panels[t])),e=this._clients.filter(t=>t.online).length,s={};return Z`<div class="page">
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
      ${this._tabs()} ${this._note?Z`<div class="note">${this._note}</div>`:Y}

      <div class="head">Wall Panels</div>
      <div class="list">
        ${!this._read?Z`<div class="empty">Looking for wall panels…</div>`:t.length?t.map(t=>{let e=this._panels[t],s=e.settings||{},a=this._area(s.home_room);return Z`<a class="row tall" href="#" @click=${e=>this._open(e,t)}>
                  ${this._pic(t)}
                  <span class="rtext"
                    ><span class="rname">${e.name||"Wall Panel"}</span
                    ><span class="rline ${this._online(e)?"ok":""}">${this._seen(e)}</span
                    ><span class="chips"
                      >${a?Z`<span class="chip">${a}</span>`:Z`<span class="chip amber">No Home Room</span>`}
                      ${s.mic?Z`<span class="chip green">Mic: ${this.hass.states[s.mic]?.attributes.friendly_name||s.mic}</span>`:Z`<span class="chip">No Mic</span>`}
                      <span class="chip"
                        >${e.pages&&e.pages.length?`Own layout for ${e.pages.length} ${1===e.pages.length?"page":"pages"}`:"Shared layout"}</span
                      ></span
                    ></span
                  >
                  <ha-svg-icon class="chev" .path=${i}></ha-svg-icon>
                </a>`}):Z`<div class="empty">No wall panels yet</div>`}
      </div>

      <div class="head">Remotes<span class="hint">ProOS Remote on the Astrion HA100</span></div>
      <div class="list">
        ${this._waiting.map(t=>Z`<div class="row waiting">
            <span class="code">${t.code}</span>
            <span class="rtext"
              ><span class="rname">New Remote Waiting</span
              ><span class="rline">${t.model||"HA100"} · ${t.serial} — accept it only if the remote in your hand shows this code</span></span
            >
            <button class="btn small blue" @click=${()=>this._accept(t.serial)}>Accept</button>
          </div>`)}
        ${this._remotes.map(t=>{let e=this._area(t.home_room);return Z`<div class="row">
            <span class="ricon blue"><ha-svg-icon .path=${"M9,2C7.89,2 7,2.89 7,4V20C7,21.11 7.89,22 9,22H15C16.11,22 17,21.11 17,20V4C17,2.89 16.11,2 15,2H13V4H11V2H9M11,6H13V8H15V10H13V12H11V10H9V8H11V6M9,14H11V16H9V14M13,14H15V16H13V14M9,18H11V20H9V18M13,18H15V20H13V18Z"}></ha-svg-icon></span>
            <span class="rtext"
              ><span class="rname">${t.name||"Remote"}</span
              ><span class="rline ${t.online?"ok":""}">${t.online?"Online":t.last_seen?"Not online":"Not seen yet"}</span
              ><span class="chips"
                >${e?Z`<span class="chip">${e}</span>`:Z`<span class="chip amber">No Home Room</span>`}
                <span class="chip">${"all"===t.rooms?"All Rooms":"Only This Room"}</span>
                ${null!=t.battery?Z`<span class="chip ${t.battery<20?"red":""}">${t.battery}%${t.docked?" · On the Dock":""}</span>`:Y}
              </span></span
            >
          </div>`})}
        ${!this._waiting.length&&!this._remotes.length?Z`<div class="empty">No remote yet</div>`:Y}
      </div>

      <div class="head">App Dashboards<span class="hint">${this._clients.length?`${e} connected`:""}</span></div>
      <div class="list">
        ${this._clients.length?this._clients.map(t=>{let e=t.name||"Dashboard";s[e]=(s[e]||0)+1;let i=e+(s[e]>1?` (${s[e]})`:""),a=t.online?t.version===this._ver?"Up to date":"Updating…":"Asleep · updates on wake";return Z`<div class="row">
                <span class="ricon"><ha-svg-icon .path=${"M19,18H5V6H19M21,4H3C1.89,4 1,4.89 1,6V18A2,2 0 0,0 3,20H21A2,2 0 0,0 23,18V6C23,4.89 22.1,4 21,4M7,8H13V13H7V8M14,8H17V10H14V8M17,11V16H14V11H17M7,14H13V16H7V14Z"}></ha-svg-icon></span>
                <span class="rtext"><span class="rname">${i}</span></span>
                <span class="chip ${!t.online?"":t.version===this._ver?"green":"amber"}">${a}</span>
              </div>`}):Z`<div class="empty">
              ${this._seenEver?"Screens have connected before but none are linked right now — they re-link within a few seconds of a dashboard being opened or woken.":"No screen has linked to this ProOS Core yet. A dashboard links itself when it opens."}
            </div>`}
        <div class="row actions"><button class="btn blue" @click=${this._publish}>Update All Dashboards</button></div>
      </div>

      <div class="head">Control a Screen</div>
      <div class="list form">
        <div class="frow">
          <select id="cs-page">
            ${tP.map(t=>Z`<option value=${t}>Go to ${t.charAt(0).toUpperCase()+t.slice(1)}</option>`)}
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
    </div>`}_open(t,e){t.preventDefault(),this._sel=e,this._forgetArm=!1,this._panels[e]?.shot&&this._shot(e),this.scrollTop=0}_renderPanel(t){let e=this._panels[t];if(!e)return Z`<div class="page">
        <div class="top"><a class="pill" href="#" @click=${this._back}>‹ Screens</a></div>
        <div class="list"><div class="empty">This panel is no longer listed.</div></div>
      </div>`;let s=e.settings||{},i=this._area(s.home_room),a=this._shots[t],o=Object.values(this.hass.areas).filter(t=>!(t.labels||[]).includes("dashboard_system")),n=Object.keys(this.hass.states).filter(t=>t.startsWith("assist_satellite."));return Z`<div class="page">
      <div class="top"><a class="pill" href="#" @click=${this._back}>‹ Screens</a></div>
      <div class="titlerow"><div><h1>${e.name||"Wall Panel"}</h1><div class="sub">${this._seen(e)}</div></div></div>
      ${this._note?Z`<div class="note">${this._note}</div>`:Y}

      <div class="head">Actual Screen</div>
      <div class="list form">
        <div class="shotrow">
          ${this._pic(t,!0)}
          <div class="rtext">
            <span class="rline wrap"
              >${a?.url?`Taken ${this._time(a.at)}, when you opened this page. A new one is taken each time you come back.`:e.shot?"Taking a picture of the screen…":"This panel cannot send a picture of itself."}</span
            >
            ${e.shot?Z`<button class="btn small" @click=${()=>this._shot(t)}>Take Another</button>`:Y}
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
            ${o.map(t=>Z`<option value=${t.area_id} ?selected=${t.area_id===s.home_room}>${t.name}</option>`)}
          </select>
        </div>
        <div class="hint2">${this._micLine(s)}</div>
      </div>

      <div class="head">Microphone</div>
      <div class="list form">
        <div class="frow">
          <select @change=${t=>this._set("mic",t.target.value||null)}>
            <option value="">No microphone — touch only</option>
            ${n.map(t=>Z`<option value=${t} ?selected=${t===s.mic}>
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
            ${[["all","Every Room"],["home",`${i||"Home Room"} Only`]].map(([t,e])=>Z`<button class=${(s.rooms||"all")===t?"on":""} @click=${()=>this._set("rooms",t)}>${e}</button>`)}
          </div>
        </div>
        <div class="setrow">
          <div class="rtext"><span class="rname">Resting Screen</span><span class="rline">The photo and clock, after the panel is left untouched</span></div>
          <div class="seg">
            ${tT.map(([t,e])=>{let i="number"==typeof s.rest?s.rest:null;return Z`<button class=${i===t?"on":""} @click=${()=>this._set("rest",t)}>${e}</button>`})}
          </div>
        </div>
        <div class="setrow">
          <div class="rtext"><span class="rname">Locked</span><span class="rline">The homeowner uses it but can't change it — everything is set here</span></div>
          <span class="chip green">Always</span>
        </div>
      </div>

      <div class="head">Forget This Panel</div>
      <div class="list form">
        <div class="frow"><button class="btn ${this._forgetArm?"red":""}" @click=${this._forget}>${this._forgetArm?"Tap Again to Forget":"Forget"}</button></div>
      </div>
    </div>`}_micLine(t){if(!t.mic)return"No microphone chosen for this panel yet.";let e=this.hass.entities[t.mic],s=e?.device_id?this.hass.devices[e.device_id]?.area_id:void 0;if(!s)return"The microphone is not in a room yet.";let i=s===t.home_room;return`The microphone hears for ${this._area(s)||s}${i?" ✓":t.home_room?" — not the home room; choose the room again to move it":""}.`}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._panels={},this._shots={},this._remotes=[],this._waiting=[],this._clients=[],this._ver=0,this._seenEver=0,this._read=!1,this._sel=null,this._forgetArm=!1,this._note="",this._first=!1,this._roomKey=t=>{if("Enter"!==t.key)return;let e=t.target;this._cmd("goto",e.value),e.value=""},this._message=()=>{let t=this.shadowRoot?.getElementById("cs-msg");this._cmd("message",t.value),t.value=""},this._back=t=>{t.preventDefault(),this._sel=null}}}tz.styles=[tR,p`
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
    `],t([tg({attribute:!1})],tz.prototype,"hass",void 0),t([tg({type:Boolean})],tz.prototype,"narrow",void 0),t([tm()],tz.prototype,"_panels",void 0),t([tm()],tz.prototype,"_shots",void 0),t([tm()],tz.prototype,"_remotes",void 0),t([tm()],tz.prototype,"_waiting",void 0),t([tm()],tz.prototype,"_clients",void 0),t([tm()],tz.prototype,"_ver",void 0),t([tm()],tz.prototype,"_seenEver",void 0),t([tm()],tz.prototype,"_read",void 0),t([tm()],tz.prototype,"_sel",void 0),t([tm()],tz.prototype,"_forgetArm",void 0),t([tm()],tz.prototype,"_note",void 0),tz=t([tv("proos-screens")],tz);let tL={lights:"Lights",climate:"Climate",access:"Access",security:"Security",irrigation:"Irrigation",cameras:"Cameras",media:"Media",music:"Music",heos:"HEOS"},tM=["lights","climate","access","security","irrigation","cameras","media","music"],tD=["lights","media","music"],tj=[["light","Lights"],["fan","Fans"],["climate","Climate"],["shade","Shades"],["vacuum","Vacuums"],["irrigation","Irrigation"]],tI="proos_on_now";class tN extends tc{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._loadAll())}updated(){document.title="Rooms – ProOS"}disconnectedCallback(){super.disconnectedCallback(),this._hvTimer&&window.clearInterval(this._hvTimer)}async _core(t,e){let s=await this.hass.fetchWithAuth(`/api/proos/${t}`,{method:void 0===e?"GET":"POST",headers:{"Content-Type":"application/json"},body:void 0===e?void 0:JSON.stringify(e)}),i=await s.json().catch(()=>({}));if(!s.ok||i&&i.error)throw Error(i&&i.error||`ProOS Core answered ${s.status}`);return i}_say(t){this._note=t,window.setTimeout(()=>{this._note===t&&(this._note="")},4e3)}async _loadAll(){let[t,e,s]=await Promise.all([this._core("navcaps").catch(()=>({})),this._core("navconfig").catch(()=>({})),this._core("project").catch(()=>({areas:{}}))]);this._caps=t||{},this._cfg=e||{},this._project=s||{areas:{}}}_isSite(t){return(this.hass.areas[t]?.labels||[]).includes("dashboard_system")}_rooms(){let t=Object.values(this.hass.areas),e=t.filter(t=>this._isSite(t.area_id)),s=t.filter(t=>!this._isSite(t.area_id)).sort((t,e)=>t.name.localeCompare(e.name));return[...e,...s]}_shownByDefault(t){let e=this._cfg;if(!e||!e.home&&!e.areas)return!1;if(Array.isArray(e.offered))return!e.offered.includes(t);let s=[].concat(Array.isArray(e.home)?e.home:[]);return Object.values(e.areas||{}).forEach(t=>Array.isArray(t)&&s.push(...t)),!s.includes(t)}_fromOrder(t,e,s){let i=(t||[]).filter(t=>e.includes(t)),a=e.filter(t=>!i.includes(t));return[...i.map(t=>({page:t,on:!0})),...a.map(t=>({page:t,on:!!s&&this._shownByDefault(t)}))]}_offered(){let t=Object.keys(tL),e=Array.isArray(this._caps.home)&&this._caps.home.length?this._caps.home:t;return t.filter(t=>e.includes(t))}_navList(t){let e=this._cfg||{},s=this._offered();if(this._isSite(t))return this._fromOrder(Array.isArray(e.home)&&e.home.length?e.home:tM,s,!0);let i=this._caps.rooms&&Array.isArray(this._caps.rooms[t])&&this._caps.rooms[t]||s,a=!!(e.areas&&Array.isArray(e.areas[t])&&e.areas[t].length),o=a?e.areas[t]:tD.filter(t=>i.includes(t)).concat(i.filter(t=>!tD.includes(t)));return this._fromOrder(o,s,a).map(t=>o.includes(t.page)?t:{page:t.page,on:!!(t.on&&i.includes(t.page))})}async _saveNav(t,e){let s={...this._cfg||{}},i=this._offered(),a=this._isSite(t)?e:this._navList(this._rooms().find(t=>this._isSite(t.area_id))?.area_id||t),o={};this._rooms().filter(t=>!this._isSite(t.area_id)).forEach(s=>{o[s.area_id]=(s.area_id===t?e:this._navList(s.area_id)).filter(t=>t.on).map(t=>t.page)});let n={...s,home:(this._isSite(t)?e:a).filter(t=>t.on).map(t=>t.page),areas:o,offered:i,on_now:this._onNow()};try{await this._core("navconfig",n),this._cfg=n,this._reloadDash("navreload"),this._say("Saved — dashboards updating")}catch(t){this._say(t.message||"Not saved")}}_onNow(){let t=this._cfg&&this._cfg.on_now||{},e={};return tj.forEach(([s])=>{e[s]="boolean"==typeof t[s]?t[s]:"light"!==s}),e}async _toggleType(t){let e;try{e=await this._core("navconfig")}catch(t){this._say("Couldn't save");return}this._cfg=e;let s=this._onNow();s[t]=!s[t];try{await this._core("navconfig",{...e,on_now:s}),this._cfg={...e,on_now:s},this._reloadDash("navreload"),this._refreshPreview()}catch(t){this._say(t.message||"Couldn't save")}}async _reloadDash(t){try{await this.hass.callService("input_text","set_value",{value:`${t}||${Date.now()}`},{entity_id:"input_text.proos_dashboard_cmd"})}catch(t){}}_avDevices(t){let e=(this._project.areas||{})[t],s=[];if(!e)return s;let i=t=>this.hass.states[t]?.attributes.friendly_name||t;return e.display&&s.push({entity_id:e.display,name:i(e.display),is_display:!0}),(e.sources||[]).forEach(t=>{let a="string"==typeof t?t:t?.entity;a&&a.startsWith("media_player.")&&a!==e.display&&s.push({entity_id:a,name:i(a),is_display:!1})}),s}async _loadShortcuts(t){try{let e=await this._core(`shortcuts/${encodeURIComponent(t)}`);this._shortcuts={...this._shortcuts,[t]:e.shortcuts||[]}}catch(e){this._shortcuts={...this._shortcuts,[t]:[]}}}async _loadDevApps(t,e){this._devApps={...this._devApps,[e]:{loading:!0}};try{let s=await this._core(`shortcuts/${encodeURIComponent(t)}/apps?target=${encodeURIComponent(e)}`);this._devApps={...this._devApps,[e]:s}}catch(t){this._devApps={...this._devApps,[e]:{err:!0,apps:[]}}}}async _scAdd(t,e,s,i){this._say("Adding…");try{await this._core(`shortcuts/${encodeURIComponent(t)}/add`,{app:s,target:e,token:i}),await this._loadShortcuts(t),this._say("Added — tap its tile to test it")}catch(t){this._say(t.message||"Add failed")}}async _scRemove(t,e,s,i){t.stopPropagation();try{await this._core(`shortcuts/${encodeURIComponent(e)}/remove`,{app:s,target:i}),await this._loadShortcuts(e),this._say("Removed")}catch(t){this._say(t.message||"Not removed")}}async _scTest(t,e,s){this._say("Testing…");try{let i=await this._core(`shortcuts/${encodeURIComponent(t)}/test`,{app:e,target:s});this._say(i.ok?i.note||"Launched — check the screen":i.error||"Did not launch")}catch(t){this._say(t.message||"Did not launch")}}async _loadChannels(t){let e={lists:{},tuners:[],favs:[]};try{e.tuners=(await this._core("channels")).tuners||[]}catch(t){e.error="Could not reach ProOS Core"}for(let t of new Set(e.tuners.map(t=>t.list).filter(Boolean)))try{e.lists[t]=await this._core(`channels/${encodeURIComponent(t)}`)}catch(t){}try{e.favs=(await this._core(`areas/${encodeURIComponent(t)}/channels?all=1`)).favourites||[]}catch(t){e.favs=[]}e.area=t,this._chan=e}async _chFav(t,e,s,i,a,o=0){try{await this._core(`areas/${encodeURIComponent(t)}/channels`,{op:e,list:s,channel:i,device:a,step:o}),this._say("add"===e?"Added":"remove"===e?"Removed":"Moved"),this._loadChannels(t)}catch(t){this._say(t.message||"Not saved")}}_ents(t){return Object.values(this.hass.entities).filter(e=>(e.area_id||(e.device_id?this.hass.devices[e.device_id]?.area_id:void 0))===t&&!e.hidden&&!e.entity_category)}_checks(t,e){let s=this._ents(t),i=[],a=(t,e)=>(t.labels||[]).includes(e),o=s.filter(t=>t.entity_id.startsWith("media_player.")),n=s.some(t=>a(t,"proos_display")),r=s.some(t=>a(t,"proos_av")||a(t,"proos_display")||a(t,"proos_source"));s.length||i.push({t:`The ${e} has nothing in it yet`,s:"Add its devices, or remove the room — it shows as “Nothing here yet”."});let l=(this._project.areas||{})[t];return n&&!(l&&l.committed)&&i.push({t:`${e} AV not committed`,s:"It has a TV but no AV scenes yet — commit them in AV Setup."}),r&&o.filter(t=>!(t.labels||[]).some(t=>/^proos_(display|source|speaker|tvaudio|avswitch)$/.test(t))).forEach(t=>i.push({t:`${this.hass.states[t.entity_id]?.attributes.friendly_name||t.entity_id} isn’t in the ${e}’s AV setup`,s:"A player with no role here — hidden from the homeowner. Give it a role in AV Setup, or leave it hidden."})),{items:i,n:new Set(s.map(t=>t.device_id||`e:${t.entity_id}`)).size}}_openHv(){this._hv=!0,this._plugs=null,this._hvTimer&&window.clearInterval(this._hvTimer);let t=0;this._hvTimer=window.setInterval(()=>{(t++,!this._hv||t>80)?window.clearInterval(this._hvTimer):this._askPreview()&&window.clearInterval(this._hvTimer)},500)}_askPreview(){try{let t=this.shadowRoot?.querySelector("#hv-frame"),e=t?.contentWindow;if(e&&"function"==typeof e._nxPlugsIn){let t=e._nxPlugsIn(this._sel);if(Array.isArray(t))return this._plugs=t,!0}}catch(t){}return!1}_refreshPreview(){let t=this.shadowRoot?.querySelector("#hv-frame");t&&(t.src=t.src)}async _togglePlug(t){let e=this.hass.entities[t];if(!e)return;let s=Array.isArray(e.labels)?e.labels.slice():[],i=s.includes(tI);try{if(!i&&!this.hass.labels?.[tI])try{await this.hass.callWS({type:"config/label_registry/create",name:tI})}catch(t){}let e=i?s.filter(t=>t!==tI):s.concat([tI]);await this.hass.callWS({type:"config/entity_registry/update",entity_id:t,labels:e}),this._say(i?"Out of On Now":"In On Now"),this._reloadDash("reload"),this._refreshPreview()}catch(t){this._say("Couldn’t save")}}render(){return this.hass?this._sel?this._renderRoom(this._sel):this._renderList():Y}_tabs(){let t=(0,tE.proSectionTabs)(window.location.pathname);return t&&t.length?Z`<div class="tabs">${t.map(t=>Z`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:Y}_renderList(){let t=this._rooms();return Z`<div class="page">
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
        ${t.map(t=>{let e=this._isSite(t.area_id)?"Home page · On Now":`${this._navList(t.area_id).filter(t=>t.on).length} icons`;return Z`<a class="row" href="#" @click=${e=>this._open(e,t.area_id)}>
            <span class="rtext"><span class="rname">${t.name}</span><span class="rline">${e}</span></span>
            <ha-svg-icon class="chev" .path=${i}></ha-svg-icon>
          </a>`})}
      </div>
    </div>`}_open(t,e){t.preventDefault(),this._sel=e,this._hv=!1,this._chan=null,this._loadShortcuts(e),this._loadChannels(e);let s=this._avDevices(e);s.length&&(this._devSel={...this._devSel,[e]:this._devSel[e]||s[0].entity_id},this._loadDevApps(e,this._devSel[e])),this.scrollTop=0}_renderRoom(t){let e=this.hass.areas[t],s=e?.name||"Room",a=this._isSite(t),o=this._navList(t),n=this._shortcuts[t],r=this._avDevices(t),l=this._devSel[t],d=l?this._devApps[l]:void 0,h=new Set((n||[]).filter(t=>t.target===l).map(t=>t.app)),c={};return r.forEach(t=>{c[t.entity_id]=t.name}),Z`<div class="page">
      <div class="top"><a class="pill" href="#" @click=${this._back}>‹ Rooms</a></div>
      <div class="titlerow"><div><h1>${s}</h1><div class="sub">${a?"The home page and On Now":"This room on the homeowner's dashboard"}</div></div></div>
      ${this._note?Z`<div class="note">${this._note}</div>`:Y}

      <div class="list">
        <a class="row" href="#" @click=${t=>{t.preventDefault(),this._openHv()}}>
          <span class="ricon blue"><ha-svg-icon .path=${"M12,9A3,3 0 0,1 15,12A3,3 0 0,1 12,15A3,3 0 0,1 9,12A3,3 0 0,1 12,9M12,4.5C17,4.5 21.27,7.61 23,12C21.27,16.39 17,19.5 12,19.5C7,19.5 2.73,16.39 1,12C2.73,7.61 7,4.5 12,4.5M3.18,12C4.83,15.36 8.24,17.5 12,17.5C15.76,17.5 19.17,15.36 20.82,12C19.17,8.64 15.76,6.5 12,6.5C8.24,6.5 4.83,8.64 3.18,12Z"}></ha-svg-icon></span>
          <span class="rtext"><span class="rname">Homeowner View</span><span class="rline">Exactly what the homeowner's ${s} page shows — live</span></span>
          <ha-svg-icon class="chev" .path=${i}></ha-svg-icon>
        </a>
      </div>

      <div class="head">Dashboard Icons</div>
      <div class="list">
        ${o.length?o.map((e,s)=>Z`<div class="row">
                <span class="rtext"><span class="rname">${tL[e.page]||e.page}</span><span class="rline">${e.on?"Shown":"Hidden"}</span></span>
                <span class="mv">
                  <button ?disabled=${0===s} @click=${()=>this._move(t,o,s,-1)} title="Earlier"><ha-svg-icon .path=${"M15.41,16.58L10.83,12L15.41,7.41L14,6L8,12L14,18L15.41,16.58Z"}></ha-svg-icon></button>
                  <button ?disabled=${s===o.length-1} @click=${()=>this._move(t,o,s,1)} title="Later"><ha-svg-icon .path=${i}></ha-svg-icon></button>
                </span>
                <button class="tog ${e.on?"on":""}" @click=${()=>this._toggleIcon(t,o,s)} aria-label="Show ${tL[e.page]}"></button>
              </div>`):Z`<div class="empty">No dashboard pages available yet.</div>`}
      </div>

      ${a?Y:Z`<div class="head">App Shortcuts</div>
            <div class="list form">
              ${void 0===n?Z`<div class="empty">Loading…</div>`:n.length?Z`<div class="grid">
                      ${n.map(e=>Z`<div class="tile" @click=${()=>this._scTest(t,e.app,e.target)} title="Tap to test on the device">
                          <button class="x" @click=${s=>this._scRemove(s,t,e.app,e.target)} title="Remove">×</button>
                          <div class="ico" style=${`background-image:url('/api/proos/apps/art/tile/${encodeURIComponent(e.app)}.png')`}></div>
                          <div class="nm">${e.name||e.app}</div>
                          <div class="tg">${c[e.target]||e.target}</div>
                        </div>`)}
                    </div>`:Z`<div class="empty">No app shortcuts yet</div>`}
              ${r.length?Z`<div class="hint2">Add a shortcut</div>
                    <div class="frow">
                      <select @change=${e=>{let s=e.target.value;this._devSel={...this._devSel,[t]:s},this._loadDevApps(t,s)}}>
                        ${r.map(t=>Z`<option value=${t.entity_id} ?selected=${t.entity_id===l}>${t.name}${t.is_display?" (display)":""}</option>`)}
                      </select>
                    </div>
                    ${!d||d.loading?Z`<div class="hint2">Reading what this device has…</div>`:d.err?Z`<div class="hint2">Couldn't read this device's apps.</div>`:Z`${d.note?Z`<div class="hint2">${d.note}</div>`:Y}
                            <div class="grid">
                              ${(d.apps||[]).map(e=>Z`<div class="tile ${h.has(e.app)?"added":""}" @click=${()=>!h.has(e.app)&&this._scAdd(t,l,e.app,e.token)}>
                                  ${e.tile?Z`<div class="ico" style=${`background-image:url('/api/proos/apps/art/tile/${encodeURIComponent(e.app)}.png')`}></div>`:Z`<div class="ico word">${e.name}</div>`}
                                  <div class="nm">${e.name}</div>
                                  <div class="tg">${h.has(e.app)?"Added":"Tap to add"}</div>
                                </div>`)}
                            </div>`}`:Z`<div class="hint2">Save the room's display in AV Setup first, then add shortcuts.</div>`}
            </div>
            ${this._renderChannels(t)}`}
      ${this._hv?this._renderHv(t,s,a):Y}
    </div>`}_renderChannels(t){let e=this._chan;if(!e||e.area!==t)return Y;let s=this._avDevices(t),i=new Set(e.tuners.map(t=>t.entity_id)),a=s.filter(t=>i.has(t.entity_id)).map(t=>({...t,...e.tuners.find(e=>e.entity_id===t.entity_id)}));return a.length?Z`<div class="head">Channels</div>
      <div class="list form">
        ${a.map(s=>{let i=s.list&&e.lists[s.list];if(!i)return Z`<div class="hint2"><b>${s.name}</b> — not on a channel list yet. Make one in Channels.</div>`;let a=(e.favs||[]).filter(t=>t.device===s.entity_id&&t.list===s.list&&!t.missing),o=new Set(a.map(t=>t.channel)),n=(i.channels||[]).filter(t=>t.confirmed&&t.shown&&!o.has(t.id)),r=(i.channels||[]).filter(t=>!t.confirmed).length;return Z`<div class="hint2"><b>${s.name}</b> · ${i.name}</div>
            <div class="hint2">Favourites · ${a.length}</div>
            ${a.length?Z`<div class="grid">
                  ${a.map((e,i)=>Z`<div class="tile ${e.confirmed&&e.shown?"":"off"}">
                      <button class="x" @click=${()=>this._chFav(t,"remove",s.list,e.channel,s.entity_id)} title="Remove">×</button>
                      ${this._chTile(e)}
                      <div class="nm">${e.name}</div>
                      <div class="mv2">
                        ${i?Z`<button @click=${()=>this._chFav(t,"move",s.list,e.channel,s.entity_id,-1)}>‹</button>`:Z`<span></span>`}
                        ${i<a.length-1?Z`<button @click=${()=>this._chFav(t,"move",s.list,e.channel,s.entity_id,1)}>›</button>`:Z`<span></span>`}
                      </div>
                    </div>`)}
                </div>`:Z`<div class="empty">No favourite channels yet</div>`}
            <div class="hint2">From the list · confirmed channels</div>
            ${n.length?Z`<div class="grid">
                  ${n.map(e=>Z`<div class="tile" @click=${()=>this._chFav(t,"add",s.list,e.id,s.entity_id)}>
                      ${this._chTile(e)}
                      <div class="nm">${e.name}</div>
                      <div class="tg">Tap to add</div>
                    </div>`)}
                </div>`:Z`<div class="empty">
                  ${!(i.channels||[]).length?"This list has no channels yet.":!(i.channels||[]).some(t=>t.confirmed)?"No channel in the list has been confirmed on the TV yet.":!(i.channels||[]).some(t=>t.confirmed&&t.shown)?"Every confirmed channel is hidden from the dashboards.":"Every confirmed channel is already a favourite."}
                </div>`}
            ${r?Z`<div class="hint2">${r} ${1===r?"channel is":"channels are"} still To Check in the list, so not offered here.</div>`:Y}`})}
      </div>`:Y}_chTile(t){return t.logo_tile?Z`<div class="ico" style=${`background-image:url('/api/proos/apps/art/tile/${encodeURIComponent(t.logo_tile)}.png')`}></div>`:Z`<div class="ico word"><b>${t.number}</b>&nbsp;${t.name}</div>`}_move(t,e,s,i){let a=e.slice(),o=s+i;[a[s],a[o]]=[a[o],a[s]],this._saveNav(t,a)}_toggleIcon(t,e,s){let i=e.map((t,e)=>e===s?{...t,on:!t.on}:t);this._saveNav(t,i)}_renderHv(t,e,s){let i=this._checks(t,e),a=this._onNow(),o=`/static/proos/dashboard.html?nxview=${encodeURIComponent(t)}`;return Z`<div class="hv" @click=${t=>t.target===t.currentTarget&&(this._hv=!1)}>
      <div class="hvcard">
        <button class="hvx" @click=${()=>this._hv=!1} aria-label="Close">×</button>
        <iframe id="hv-frame" title="Homeowner View" src=${o}></iframe>
        <div class="hvside">
          <h2>${e}</h2>
          <div class="hint2">Exactly what the homeowner’s ${e} page shows — live, and it fills itself from what is in the room. Nothing can be sent from this preview.</div>
          <div class="head">Setting Up</div>
          ${i.items.map(t=>Z`<div class="hvrow"><span class="dot"></span><div><b>${t.t}</b><small>${t.s}</small></div></div>`)}
          <div class="hvrow">
            <span class="dot ok"></span>
            <div><b>${i.items.length?"Everything else here is set up":"Everything here is set up"}</b><small>${i.n} ${1===i.n?"device":"devices"} in the room</small></div>
          </div>
          ${s||this._plugs&&this._plugs.length?Z`<div class="head">On Now</div>
                ${s?tj.map(([t,e])=>Z`<div class="hvrow"><div><b>${e}</b></div><button class="tog ${a[t]?"on":""}" @click=${()=>this._toggleType(t)} aria-label="Show ${e} in On Now"></button></div>`):Y}
                ${(this._plugs||[]).map(t=>{let e=this.hass.entities[t.lead],s=!!e&&(e.labels||[]).includes(tI);return Z`<div class="hvrow">
                    <div><b>${t.name}</b><small>${s?"Shows in On Now when it is on":"Not in On Now"}</small></div>
                    <button class="tog ${s?"on":""}" @click=${()=>this._togglePlug(t.lead)}></button>
                  </div>`})}`:Y}
        </div>
      </div>
    </div>`}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._sel=null,this._note="",this._caps={},this._cfg=null,this._project={areas:{}},this._shortcuts={},this._devApps={},this._devSel={},this._chan=null,this._hv=!1,this._plugs=null,this._first=!1,this._back=t=>{t.preventDefault(),this._sel=null,this._hv=!1}}}tN.styles=[tR,p`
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
    `],t([tg({attribute:!1})],tN.prototype,"hass",void 0),t([tg({type:Boolean})],tN.prototype,"narrow",void 0),t([tm()],tN.prototype,"_sel",void 0),t([tm()],tN.prototype,"_note",void 0),t([tm()],tN.prototype,"_caps",void 0),t([tm()],tN.prototype,"_cfg",void 0),t([tm()],tN.prototype,"_project",void 0),t([tm()],tN.prototype,"_shortcuts",void 0),t([tm()],tN.prototype,"_devApps",void 0),t([tm()],tN.prototype,"_devSel",void 0),t([tm()],tN.prototype,"_chan",void 0),t([tm()],tN.prototype,"_hv",void 0),t([tm()],tN.prototype,"_plugs",void 0),tN=t([tv("proos-dash-rooms")],tN);let tU={fta:"FTA",foxtel:"FOX",fetch:"FETCH",other:"TV"};class tW extends tc{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="Channels – ProOS"}async _get(t){return(await this.hass.fetchWithAuth(`/api/proos/${t}`)).json()}async _post(t,e){let s=await this.hass.fetchWithAuth(`/api/proos/${t}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(e||{})}),i={};try{i=await s.json()}catch(t){}return s.ok||i.error||(i.error=`ProOS Core answered ${s.status}`),i}_say(t){this._note=t,window.setTimeout(()=>{this._note===t&&(this._note="")},4e3)}async _load(){try{this._data=await this._get("channels")}catch(t){this._data={error:"Could not reach ProOS Core"}}if("edit"===this._view&&this._lid)try{this._list=await this._get(`channels/${encodeURIComponent(this._lid)}`)}catch(t){this._list=null}}_tvName(t){let e=(this._data&&this._data.tuners||[]).find(e=>e.entity_id===t);return e?e.name:t}_tile(t,e=""){return t&&t.logo_tile?Z`<span class="lg ${e} logo"><img alt="" src=${`/api/proos/apps/art/tile/${encodeURIComponent(t.logo_tile)}.png`} /></span>`:Z`<span class="lg ${e}"><b>${t.number}</b><i>${t.name}</i></span>`}render(){if(!this.hass)return Y;let t=this._data,e=(0,tE.proSectionTabs)(window.location.pathname),s=Z`<div class="top">
        ${"lists"===this._view?Z`<button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>`:Z`<a class="pill" href="#" @click=${this._back}>‹ Channels</a>`}
      </div>
      <div class="titlerow">
        <div>
          <h1>${"edit"===this._view&&this._list?this._list.name:"new"===this._view?"New Channel List":"Channels"}</h1>
          <div class="sub">
            ${"edit"===this._view&&this._list?`${this._list.count} channels \xb7 ${this._list.confirmed} confirmed \xb7 ${(this._list.used_by||[]).length?`used by ${this._list.used_by.map(t=>this._tvName(t)).join(", ")}`:"not used by a TV yet"}`:"lists"===this._view?"One list per TV service in the house":""}
          </div>
        </div>
      </div>
      ${"lists"===this._view&&e&&e.length?Z`<div class="tabs">${e.map(t=>Z`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:Y}
      ${this._note?Z`<div class="note">${this._note}</div>`:Y}`;return t?t.error?Z`<div class="page">${s}<div class="list"><div class="empty">${t.error}</div></div></div>`:Z`<div class="page">
      ${s} ${"new"===this._view?this._renderNew():"edit"===this._view?this._renderEdit():this._renderLists()}
    </div>`:Z`<div class="page">${s}<div class="list"><div class="empty">Loading…</div></div></div>`}_renderLists(){let t=this._data.lists||[];return Z`${this._undo?Z`<div class="note">${this._undo.name} deleted. <button class="btn small" @click=${this._undoRemove}>Undo</button></div>`:Y}
      <div class="cards">
        ${t.map(t=>Z`<button class="card" @click=${()=>this._openList(t.id)}>
            <div class="ctop">
              <span class="badge s-${t.service}">${tU[t.service]||"TV"}</span>
              <div><div class="t1">${t.name}</div><div class="t2">${t.count} channels · ${t.confirmed} confirmed</div></div>
            </div>
            <div>
              ${t.to_check?Z`<span class="chip amber">${t.to_check} to check</span>`:t.count?Z`<span class="chip green">All confirmed</span>`:Z`<span class="chip">Empty</span>`}
            </div>
            <div class="t2">${(t.used_by||[]).length?`Used by ${t.used_by.map(t=>this._tvName(t)).join(", ")}`:"Not used by a TV yet"}</div>
          </button>`)}
        <button class="card new" @click=${this._new}>
          <div class="t1">+ New Channel List</div>
          <div class="t2">Free-to-air, Foxtel, Fetch TV or other</div>
        </button>
      </div>`}_openList(t){this._view="edit",this._lid=t,this._sel=null,this._q="",this._filter="all",this._ask=null,this._list=null,this._load()}_renderNew(){let t=this._data,e=t.services||{},s=(t.starts||[]).filter(t=>t.service===this._svc);return Z`<div class="head">What Is It For</div>
      <div class="list form">
        <div class="frow">
          <div class="seg">
            ${["fta","foxtel","fetch","other"].map(t=>Z`<button class=${this._svc===t?"on":""} @click=${()=>this._svc=t}>${e[t]||t}</button>`)}
          </div>
        </div>
      </div>
      <div class="head">Used By</div>
      <div class="list form">
        <div class="frow chips">
          ${(t.tuners||[]).length?(t.tuners||[]).map(t=>{let e=!!t.list,s=this._used.includes(t.entity_id);return Z`<button class="chipbtn ${s?"on":""}" ?disabled=${e} @click=${()=>this._useNew(t.entity_id)}>
                  ${t.name}${e?" · uses another list":""}
                </button>`}):Z`<span class="t2">No TV takes a channel number</span>`}
        </div>
        ${"fta"!==this._svc?Z`<div class="hint2">ProOS can’t send a channel number to a ${e[this._svc]||""} box yet. The list can still be built now; its page comes later.</div>`:Y}
      </div>
      <div class="head">Start From</div>
      <div class="list form">
        <div class="frow chips">
          ${s.map(t=>Z`<button class="btn blue" @click=${()=>this._create("proos",t.region)}>Use ProOS’s ${t.region} List · ${t.count}</button>`)}
          <button class="btn" @click=${()=>this._create("empty","")}>Start Empty</button>
        </div>
        ${!s.length?Z`<div class="hint2">ProOS has no starting list for this yet.</div>`:Y}
        <div class="hint2">
          Every channel in ProOS’s starting list begins as To Check. Nothing reaches the dashboards or voice until it has been checked on the TV:
          Send puts the number on the TV, you look, then Confirm.
        </div>
      </div>`}_useNew(t){this._used=this._used.includes(t)?this._used.filter(e=>e!==t):[...this._used,t]}async _create(t,e){let s=await this._post("channels/new",{service:this._svc,region:e||"",used_by:this._used,start:t});s.error?this._say(s.error):(this._say(`Created ${s.list.name}`),this._openList(s.list.id))}_rows(){let t=this._list;if(!t)return[];let e=this._q.trim().toLowerCase();return(t.channels||[]).filter(t=>("all"===this._filter||"check"===this._filter&&!t.confirmed||"hidden"===this._filter&&!t.shown)&&(!e||0===t.number.indexOf(e)||t.name.toLowerCase().includes(e)||(t.aka||[]).some(t=>t.toLowerCase().includes(e))))}_renderEdit(){let t=this._list;if(!t)return Z`<div class="list"><div class="empty">Loading…</div></div>`;if(t.error)return Z`<div class="list"><div class="empty">${t.error}</div></div>`;let e=this._data.lists||[],s=this._rows();return Z`<div class="head">Used By</div>
      <div class="list form">
        <div class="frow chips">
          ${(this._data.tuners||[]).length?(this._data.tuners||[]).map(s=>{let i=(t.used_by||[]).includes(s.entity_id),a=s.list&&s.list!==t.id?e.find(t=>t.id===s.list):null;return Z`<button class="chipbtn ${i?"on":""}" ?disabled=${!!(s.list&&s.list!==t.id)} @click=${()=>this._listUse(s.entity_id)}>
                  ${s.name}${s.list&&s.list!==t.id?` \xb7 uses ${a?a.name:"another list"}`:""}
                </button>`}):Z`<span class="t2">No TV takes a channel number</span>`}
        </div>
      </div>
      <div class="tools">
        <input class="q" placeholder="Search by name or number" .value=${this._q} @input=${t=>this._q=t.target.value} />
        <div class="seg">
          ${[["all",`All ${t.count}`],["check",`To Check ${t.to_check}`],["hidden",`Hidden ${t.hidden}`]].map(([t,e])=>Z`<button class=${this._filter===t?"on":""} @click=${()=>this._filter=t}>${e}</button>`)}
        </div>
        <button class="btn" @click=${()=>this._select("__new")}>+ Add Channel</button>
      </div>
      <div class="split">
        <div class="list tbl">
          ${s.length?s.map(t=>Z`<div class="row ${this._sel===t.id?"sel":""}" @click=${()=>this._select(t.id)}>
                  ${this._tile(t,"s")}
                  <span class="no">${t.number}</span>
                  <span class="rtext"
                    ><span class="rname">${t.name}</span>${(t.aka||[]).length?Z`<span class="rline">Also called: ${t.aka.join(", ")}</span>`:Y}</span
                  >
                  <span class="chip">${t.type}</span>
                  ${t.shown?Y:Z`<span class="chip">Hidden</span>`}
                  ${t.confirmed?Z`<span class="chip green">Confirmed</span>`:Z`<span class="chip amber">To Check</span>`}
                </div>`):Z`<div class="empty">${(t.channels||[]).length?"No channel matches.":"No channels yet. Add the first one."}</div>`}
        </div>
        <div class="list side">${this._renderSide()}</div>
      </div>
      <div class="foot">
        ${this._ask&&"list"===this._ask.kind?Z`<span>Delete this list?</span><button class="btn red" @click=${this._removeList}>Delete</button><button class="btn" @click=${()=>this._ask=null}>Keep</button>`:Z`<button class="btn" @click=${()=>this._ask={kind:"list"}}>Delete This List</button>`}
      </div>`}_select(t){this._sel=t,this._ask=null;let e=this._list,s="__new"===t?null:(e.channels||[]).find(e=>e.id===t);this._type=s?s.type:"General"}_renderSide(){let t=this._list;if(!this._sel)return Z`<div class="empty">Choose a channel to check or change it.</div>`;let e="__new"===this._sel,s=e?{number:"",name:"",aka:[],type:"General",shown:!0}:(t.channels||[]).find(t=>t.id===this._sel);if(!s)return Z`<div class="empty">That channel has gone.</div>`;let i=this._data.types||["General"],a=t.used_by||[];return Z`<div class="sidein">
      <div class="shead">
        <b>${e?"New Channel":"Channel"}</b>
        ${s.confirmed?Z`<span class="chip green">Confirmed on ${this._tvName(s.confirmed.on)} · ${new Date(1e3*s.confirmed.at).toLocaleDateString()}${s.confirmed.by?` \xb7 ${s.confirmed.by}`:""}</span>`:e?Y:Z`<span class="chip amber">To Check</span>`}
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
      <div class="seg wrap">${i.map(t=>Z`<button class=${this._type===t?"on":""} @click=${()=>this._type=t}>${t}</button>`)}</div>
      <label class="chk"><input type="checkbox" id="ch-shown" ?checked=${s.shown} /> Shown on dashboards<span class="t2">Hidden channels stay for voice and typed numbers</span></label>
      <div class="acts">
        <button class="btn blue" @click=${this._save}>${e?"Add Channel":"Save"}</button>
        ${e?Y:this._ask&&"rm"===this._ask.kind?Z`<span>Remove ${s.name}?</span><button class="btn red" @click=${this._remove}>Remove</button><button class="btn" @click=${()=>this._ask=null}>Keep</button>`:Z`<button class="btn" @click=${()=>this._ask={kind:"rm"}}>Remove</button>`}
        ${s.confirmed?Z`<button class="btn" @click=${this._unconfirm}>Mark To Check</button>`:Y}
      </div>
      ${e?Y:a.length?a.map(t=>{let e=this._ask&&"off"===this._ask.kind&&this._ask.dev===t,i=this._sent[`${s.id}|${t}|${s.number}`];return Z`<div class="test">
                <div class="rtext">
                  <span class="rname">${this._tvName(t)}</span>
                  <span class="rline"
                    >${e?"The TV is off. Sending turns it on.":s.confirmed?i?`Sent ${s.number} to test this TV.`:`Puts ${s.number} on the TV to test it.`:i?`Sent ${s.number}. Look at the TV, then confirm.`:`Puts ${s.number} on the TV so you can check it.`}</span
                  >
                </div>
                ${e?Z`<button class="btn" @click=${()=>this._send(t,!0)}>Send Anyway</button><button class="btn" @click=${()=>this._ask=null}>Cancel</button>`:Z`<button class="btn" @click=${()=>this._send(t,!1)}>Send</button>
                      ${s.confirmed?Y:Z`<button class="btn blue" ?disabled=${!i} @click=${()=>this._confirm(t)}>Confirm</button>`}`}
              </div>`}):Z`<div class="hint2">No TV uses this list yet</div>`}
      <div class="hint2">A changed number goes back to To Check, because the TV was checked on the old one. Type is what “put on the news” uses.</div>
    </div>`}_form(){let t=t=>this.shadowRoot.getElementById(t);return{number:(t("ch-no").value||"").trim(),name:(t("ch-nm").value||"").trim(),aka:t("ch-aka").value||"",type:this._type,shown:!!t("ch-shown").checked}}async _listUse(t){let e=this._list,s=(e.used_by||[]).slice(),i=s.indexOf(t);i>=0?s.splice(i,1):s.push(t);let a=await this._post(`channels/${encodeURIComponent(e.id)}/used_by`,{used_by:s});a.error?this._say(a.error):(this._say(`${i>=0?"Taken off":"Added"}: ${this._tvName(t)}`),this._load())}_tvOff(t){let e=this.hass.states[t];return!e||["off","unavailable","standby"].includes(e.state)}async _send(t,e){let s=(this._list.channels||[]).find(t=>t.id===this._sel);if(!s)return;if(!e&&this._tvOff(t)){this._ask={kind:"off",dev:t};return}this._ask=null;let i=await this._post(`channels/${encodeURIComponent(this._lid)}/send`,{channel:s.id,device:t});i.error?this._say(i.error):(this._sent={...this._sent,[`${s.id}|${t}|${s.number}`]:Date.now()},this._say(`Sent ${s.number} to ${this._tvName(t)}`))}async _confirm(t){let e=await this._post(`channels/${encodeURIComponent(this._lid)}/confirm`,{channel:this._sel,device:t});e.error?this._say(e.error):(this._say("Confirmed"),this._load())}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._view="lists",this._data=null,this._list=null,this._lid=null,this._sel=null,this._q="",this._filter="all",this._svc="fta",this._used=[],this._ask=null,this._undo=null,this._sent={},this._note="",this._type="General",this._first=!1,this._back=t=>{t.preventDefault(),this._view="lists",this._ask=null,this._load()},this._new=()=>{this._view="new",this._svc="fta",this._used=[]},this._save=async()=>{let t,e=this._form(),s=encodeURIComponent(this._lid);("__new"===this._sel?(t=await this._post(`channels/${s}/add`,e)).error||(this._sel=t.channel.id):t=await this._post(`channels/${s}/update`,{channel:this._sel,fields:e}),t.error)?this._say(t.error):(this._say(t.channel&&!t.channel.confirmed&&"__new"!==this._sel?"Saved · To Check":"Saved"),this._ask=null,this._load())},this._remove=async()=>{let t=await this._post(`channels/${encodeURIComponent(this._lid)}/remove`,{channel:this._sel});t.error?this._say(t.error):(this._sel=null,this._ask=null,this._say("Removed"),this._load())},this._unconfirm=async()=>{let t=await this._post(`channels/${encodeURIComponent(this._lid)}/unconfirm`,{channel:this._sel});t.error&&this._say(t.error),this._load()},this._removeList=async()=>{let t=this._lid,e=this._list&&this._list.name||"The list",s=await this._post(`channels/${encodeURIComponent(t)}/remove_list`,{});s.error?this._say(s.error):(this._undo={id:t,name:e},this._view="lists",this._ask=null,this._load())},this._undoRemove=async()=>{let t=this._undo;if(!t)return;let e=await this._post(`channels/${encodeURIComponent(t.id)}/undo_remove`,{});e.error?this._say(e.error):(this._undo=null,this._say(`${t.name} is back`),this._load())}}}tW.styles=[tR,p`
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
    `],t([tg({attribute:!1})],tW.prototype,"hass",void 0),t([tg({type:Boolean})],tW.prototype,"narrow",void 0),t([tm()],tW.prototype,"_view",void 0),t([tm()],tW.prototype,"_data",void 0),t([tm()],tW.prototype,"_list",void 0),t([tm()],tW.prototype,"_lid",void 0),t([tm()],tW.prototype,"_sel",void 0),t([tm()],tW.prototype,"_q",void 0),t([tm()],tW.prototype,"_filter",void 0),t([tm()],tW.prototype,"_svc",void 0),t([tm()],tW.prototype,"_used",void 0),t([tm()],tW.prototype,"_ask",void 0),t([tm()],tW.prototype,"_undo",void 0),t([tm()],tW.prototype,"_sent",void 0),t([tm()],tW.prototype,"_note",void 0),t([tm()],tW.prototype,"_type",void 0),tW=t([tv("proos-channels")],tW);class tB extends tc{willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}updated(){document.title="App Tiles – ProOS"}async _load(){try{let t=await this.hass.fetchWithAuth("/api/proos/apps/art/list"),e=await t.json().catch(()=>({}));this._d=t.ok?e:{error:e.error||`ProOS Core answered ${t.status}`}}catch(t){this._d={error:"ProOS Core unreachable"}}}render(){if(!this.hass)return Y;let t=this._d,e=(0,tE.proSectionTabs)(window.location.pathname),s=t&&t.tiles||[],i=this._q.trim().toLowerCase(),a=t=>!i||String(t.slug).toLowerCase().includes(i),o=s.filter(t=>!/^channel_/.test(t.slug)).filter(a),n=s.filter(t=>/^channel_/.test(t.slug)).filter(a),r=t&&t.connect||{},l=(t&&t.audit||{}).missing||[];return Z`<div class="page">
      <div class="top">
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <div class="titlerow">
        <div>
          <h1>App Tiles</h1>
          <div class="sub">Made on ProOS Connect — this box shows what it has</div>
        </div>
      </div>
      ${e&&e.length?Z`<div class="tabs">${e.map(t=>Z`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:Y}
      ${!t?Z`<div class="list"><div class="empty">Reading the tiles…</div></div>`:t.error?Z`<div class="list"><div class="empty">Couldn't read the tiles — ${t.error}</div></div>`:Z`<div class="list">
                <div class="row">
                  <span class="rtext"
                    ><span class="rname">${r.live?"From ProOS Connect":"Not mirroring yet"}</span
                    ><span class="rline"
                      >${r.live?`${r.tiles||0} ${1===(r.tiles||0)?"tile":"tiles"} in the library`:""}${(r.failed||[]).length?` \xb7 ${r.failed.length} still to arrive`:""}${l.length?` \xb7 ${l.length} ${1===l.length?"app here still shows":"apps here still show"} a wordmark — ProOS Connect has been told: ${l.map(t=>t.name||t.slug).join(", ")}`:""}</span
                    ></span
                  >
                  <span class="chip ${r.live?"green":"amber"}">${r.live?"Live":"Waiting"}</span>
                </div>
              </div>
              <div class="tools"><input class="q" placeholder="Filter tiles…" .value=${this._q} @input=${t=>this._q=t.target.value} /></div>
              <div class="head">Apps · ${o.length}</div>
              <div class="grid">${o.map(t=>this._card(t))}</div>
              ${n.length?Z`<div class="head">Channels · ${n.length}</div><div class="grid">${n.map(t=>this._card(t))}</div>`:Y}`}
    </div>`}_card(t){return Z`<div class="tile ${"hidden"===t.origin?"hid":""}">
      <div class="art"><img loading="lazy" alt="" src=${`/api/proos/apps/art/tile/${encodeURIComponent(t.slug)}.png`} /></div>
      <div class="nm">${t.slug}</div>
    </div>`}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._d=null,this._q="",this._first=!1}}tB.styles=[tR,p`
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
    `],t([tg({attribute:!1})],tB.prototype,"hass",void 0),t([tg({type:Boolean})],tB.prototype,"narrow",void 0),t([tm()],tB.prototype,"_d",void 0),t([tm()],tB.prototype,"_q",void 0),tB=t([tv("proos-tiles")],tB),window.__proosKit["components/ha-dialog"],window.__proosKit["components/ha-dialog-footer"],window.__proosKit["components/ha-button"],window.__proosKit["components/ha-spinner"];class tq extends tc{_roomPhoto(t,e){if(e)return e;if(!this._catAsked&&this.hass&&(this._catAsked=!0,this.hass.fetchWithAuth("/api/proos/rooms/photos").then(t=>t.ok?t.json():null).then(t=>{t&&(this._cat={catalog:t.catalog||[],default:"string"==typeof t.default?t.default:""})}).catch(()=>void 0)),!this._cat)return null;let s=String(t||"").toLowerCase().replace(/[^a-z0-9 ]+/g," ");for(let t of this._cat.catalog)for(let e of t.keywords||[])if(e&&s.includes(e))return t.url;return this._cat.default||null}_avRole(t){let e=new Set;Object.values(this.hass.entities).filter(e=>e.device_id===t).forEach(t=>(t.labels||[]).forEach(t=>e.add(t)));let s=[...e].find(t=>t.startsWith("proos_input_")),i=s?s.slice(12).replace(/_/g," ").toUpperCase():"";if(e.has("proos_display"))return"Display";if(e.has("proos_source"))return["Source",i].filter(Boolean).join(" · ");let a=e.has("proos_tvaudio"),o=e.has("proos_speaker");return a&&o?"TV audio and speakers":a?"TV audio":o?"Speakers":void 0}get _areaId(){return decodeURIComponent(this.areaId||"")}updated(){let t=this.hass?.areas[this._areaId];t&&(document.title=`${t.name} – ProOS`)}render(){if(!this.hass)return Y;let t=this.hass.areas[this._areaId];if(!t)return Z`<div class="page">
        <a class="pill" href="/config/areas/dashboard">‹ Areas</a>
        <h1>Room not found</h1>
      </div>`;let{devices:e,entities:a,states:r}=this.hass,l=Object.values(e).filter(e=>e.area_id===t.area_id&&!e.disabled_by).sort((t,e)=>(t.name_by_user||t.name||"").localeCompare(e.name_by_user||e.name||"")),d=Object.keys(r).filter(s=>{let i=a[s];return!!i&&(i.area_id??(i.device_id?e[i.device_id]?.area_id:void 0))===t.area_id}),h=d.filter(t=>t.startsWith("scene.")),c=d.filter(t=>t.startsWith("automation.")),p=d.filter(t=>t.startsWith("script.")).sort((t,e)=>String(r[t].attributes.friendly_name||t).localeCompare(String(r[e].attributes.friendly_name||e))),v=d.filter(t=>t.startsWith("light.")&&"on"===r[t].state).length,u=d.filter(t=>t.startsWith("media_player.")).map(t=>r[t]).find(t=>!["off","unavailable","unknown","standby"].includes(t.state)),g=v?1===v?"Lights On":`${v} Lights On`:u?this.hass.formatEntityState(u):"Off",m=t=>{let e=Object.values(a).find(e=>e.device_id===t&&!e.entity_category&&!e.hidden&&r[e.entity_id]);return e?{kind:e.entity_id.split(".")[0].replace("_"," "),text:this.hass.formatEntityState(r[e.entity_id]),on:["on","playing","open"].includes(r[e.entity_id].state)}:void 0};return Z`<div class="page">
      <div class="top">
        <a class="pill" href="/config/areas/dashboard">‹ Areas</a>
        <button class="assist" @click=${this._assist}>
          ${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}
        </button>
      </div>
      ${""}
      <div class="hero">
        ${this._roomPhoto(t.name,t.picture)?Z`<img src=${this._roomPhoto(t.name,t.picture)} alt="" />`:Z`<div class="nopic"></div>`}
        <div class="shade"></div>
        <div class="herotext">
          <div class="eyebrow">
            ${Array.isArray(t.labels)&&t.labels.includes("dashboard_system")?"HOME":"ROOM"}
          </div>
          <div class="name">${t.name}</div>
          <div class="chips">
            <span class="hchip">${l.length} ${1===l.length?"device":"devices"}</span>
            ${t.floor_id&&this.hass.floors[t.floor_id]?Z`<span class="hchip">${this.hass.floors[t.floor_id].name}</span>`:Y}
            ${g?Z`<span class="hchip">${g}</span>`:Y}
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
            ${l.length?l.map(t=>{let e=m(t.id),a=this._avRole(t.id),r=a?.startsWith("Display")?n:a?.startsWith("Source")?s:a?o:"M3 6H21V4H3C1.9 4 1 4.9 1 6V18C1 19.1 1.9 20 3 20H7V18H3V6M13 12H9V13.78C8.39 14.33 8 15.11 8 16C8 16.89 8.39 17.67 9 18.22V20H13V18.22C13.61 17.67 14 16.88 14 16S13.61 14.33 13 13.78V12M11 17.5C10.17 17.5 9.5 16.83 9.5 16S10.17 14.5 11 14.5 12.5 15.17 12.5 16 11.83 17.5 11 17.5M22 8H16C15.5 8 15 8.5 15 9V19C15 19.5 15.5 20 16 20H22C22.5 20 23 19.5 23 19V9C23 8.5 22.5 8 22 8M21 18H17V10H21V18Z";return Z`<a
                      class="row"
                      href=${`/config/proos-device/${t.id}`}
                    >
                      <span class="ricon"
                        ><ha-svg-icon .path=${r}></ha-svg-icon
                      ></span>
                      <span class="rtext"
                        ><span class="rname">${t.name_by_user||t.name}</span
                        ><span class="rline"
                          >${(a?[a,a.startsWith("Source")?void 0:t.manufacturer||t.model]:[e?.kind,t.model]).filter(Boolean).join(" · ")}</span
                        ></span
                      >
                      ${e?Z`<span class="chip ${e.on?"green":""}">${e.text}</span>`:Y}
                      <ha-svg-icon
                        class="chev"
                        .path=${i}
                      ></ha-svg-icon>
                    </a>`}):Z`<div class="empty">No devices in this room yet.</div>`}
          </div>
        </div>
        <div>
          <div class="head">In This Area</div>
          <div class="list">
            ${this.hass.user?.is_admin?Z`<button class="row rowbtn" @click=${this._avOpenDialog}>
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
                        .path=${i}
                      ></ha-svg-icon>
                    </button>
                    ${l.some(t=>(this._avRole(t.id)||"").startsWith("Display"))?Z`<button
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
                              .path=${i}
                            ></ha-svg-icon>
                          </button>`:Y}`:Y}
            <a class="row" href="/config/scene/dashboard">
              <span class="ricon blue"
                ><ha-svg-icon .path=${"M12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2C17.5,2 22,6 22,11A6,6 0 0,1 16,17H14.2C13.9,17 13.7,17.2 13.7,17.5C13.7,17.6 13.8,17.7 13.8,17.8C14.2,18.3 14.4,18.9 14.4,19.5C14.5,20.9 13.4,22 12,22M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20C12.3,20 12.5,19.8 12.5,19.5C12.5,19.3 12.4,19.2 12.4,19.1C12,18.6 11.8,18.1 11.8,17.5C11.8,16.1 12.9,15 14.3,15H16A4,4 0 0,0 20,11C20,7.1 16.4,4 12,4M6.5,10C7.3,10 8,10.7 8,11.5C8,12.3 7.3,13 6.5,13C5.7,13 5,12.3 5,11.5C5,10.7 5.7,10 6.5,10M9.5,6C10.3,6 11,6.7 11,7.5C11,8.3 10.3,9 9.5,9C8.7,9 8,8.3 8,7.5C8,6.7 8.7,6 9.5,6M14.5,6C15.3,6 16,6.7 16,7.5C16,8.3 15.3,9 14.5,9C13.7,9 13,8.3 13,7.5C13,6.7 13.7,6 14.5,6M17.5,10C18.3,10 19,10.7 19,11.5C19,12.3 18.3,13 17.5,13C16.7,13 16,12.3 16,11.5C16,10.7 16.7,10 17.5,10Z"}></ha-svg-icon
              ></span>
              <span class="rtext"
                ><span class="rname">Scenes</span
                ><span class="rline"
                  >${h.length?h.map(t=>r[t].attributes.friendly_name).join(" · "):"None in this room"}</span
                ></span
              >
              <span class="count">${h.length}</span>
              <ha-svg-icon class="chev" .path=${i}></ha-svg-icon>
            </a>
            <a class="row" href="/config/script/dashboard">
              <span class="ricon"
                ><ha-svg-icon .path=${"M17.8,20C17.4,21.2 16.3,22 15,22H5C3.3,22 2,20.7 2,19V18H5L14.2,18C14.6,19.2 15.7,20 17,20H17.8M19,2C20.7,2 22,3.3 22,5V6H20V5C20,4.4 19.6,4 19,4C18.4,4 18,4.4 18,5V18H17C16.4,18 16,17.6 16,17V16H5V5C5,3.3 6.3,2 8,2H19M8,6V8H15V6H8M8,10V12H14V10H8Z"}></ha-svg-icon
              ></span>
              <span class="rtext"
                ><span class="rname"
                  >${this.hass.localize("ui.panel.config.script.caption")||"Scripts"}</span
                ><span class="rline"
                  >${p.length?p.map(e=>String(r[e].attributes.friendly_name||e).replace(RegExp(`^ProOS \xb7 ${t.name.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")} \xb7 `),"")).join(" · "):"None in this room"}</span
                ></span
              >
              <span class="count">${p.length}</span>
              <ha-svg-icon class="chev" .path=${i}></ha-svg-icon>
            </a>
            <a class="row" href="/config/automation/dashboard">
              <span class="ricon"
                ><ha-svg-icon .path=${"M17.5 15.5C17.5 16.61 16.61 17.5 15.5 17.5S13.5 16.61 13.5 15.5 14.4 13.5 15.5 13.5 17.5 14.4 17.5 15.5M8.5 13.5C7.4 13.5 6.5 14.4 6.5 15.5S7.4 17.5 8.5 17.5 10.5 16.61 10.5 15.5 9.61 13.5 8.5 13.5M23 15V18C23 18.55 22.55 19 22 19H21V20C21 21.11 20.11 22 19 22H5C3.9 22 3 21.11 3 20V19H2C1.45 19 1 18.55 1 18V15C1 14.45 1.45 14 2 14H3C3 10.13 6.13 7 10 7H11V5.73C10.4 5.39 10 4.74 10 4C10 2.9 10.9 2 12 2S14 2.9 14 4C14 4.74 13.6 5.39 13 5.73V7H14C17.87 7 21 10.13 21 14H22C22.55 14 23 14.45 23 15M21 16H19V14C19 11.24 16.76 9 14 9H10C7.24 9 5 11.24 5 14V16H3V17H5V20H19V17H21V16Z"}></ha-svg-icon
              ></span>
              <span class="rtext"
                ><span class="rname">Automations</span
                ><span class="rline"
                  >${c.length?c.map(t=>r[t].attributes.friendly_name).join(" · "):"None in this room"}</span
                ></span
              >
              <span class="count">${c.length}</span>
              <ha-svg-icon class="chev" .path=${i}></ha-svg-icon>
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
              <ha-svg-icon class="chev" .path=${i}></ha-svg-icon>
            </a>
          </div>
        </div>
      </div>
      ${this._renderAv(t.name)} ${this._renderTest(t.name)}
    </div>`}disconnectedCallback(){super.disconnectedCallback(),this._tStop()}_tStop(){this._tTimer&&window.clearTimeout(this._tTimer),this._tTimer=void 0}async _tRead(){try{this._tRun=await this._core(`rooms/${encodeURIComponent(this._areaId)}/prove`),this._tErr=""}catch(t){this._tErr=t.message}this._tStop(),this._tOpen&&this._tRun?.state==="running"&&(this._tTimer=window.setTimeout(()=>this._tRead(),1500))}_tOpenDialog(){this._tOpen=!0,this._tRun=void 0,this._tErr="",this._tRead()}_tClose(){this._tOpen=!1,this._tStop()}async _tStart(){this._tBusy=!0,this._tErr="";try{await this._core(`rooms/${encodeURIComponent(this._areaId)}/prove`,{}),await this._tRead()}catch(t){this._tErr=t.message}this._tBusy=!1}async _tAnswer(t){let e=this._tRun?.asking;if(e){try{await this._core(`rooms/${encodeURIComponent(this._areaId)}/prove/answer`,{id:e.id,yes:t})}catch(t){this._tErr=t.message}this._tRead()}}_renderTest(t){if(!this._tOpen)return Y;let e=this._tRun,s=e?.state==="running",i=e?.steps||[],a=e?.plan||[],o=i.map(t=>({alias:t.alias,step:t}));s&&(e.current&&!i.some(t=>t.alias===e.current)&&o.push({alias:e.current,now:!0}),a.filter(t=>!o.some(e=>e.alias.startsWith(t))).forEach(t=>o.push({alias:t})));let n=e?s?"ProOS is running each activity and reading every device back. The room ends off.":"done"===e.state?`${e.passed??0} of ${e.total??i.length} passed. The room was left off.`:"error"===e.state?e.error:"ProOS runs each of this room's activities and reads every device back, then turns the room off. The TV and speakers in this room will turn on and change while it runs.":"Asking ProOS…";return Z`<ha-dialog
      .open=${this._tOpen}
      header-title="Test the Room"
      header-subtitle=${t}
      @closed=${this._tClose}
    >
      <div class="avbody">
        <div class="avnote avlead">${n}</div>
        ${o.length?Z`<div class="list avlist">
                ${o.map(t=>Z`<div class="row avrow trow ${t.now?"now":""}">
                      <span class="ricon">${(t=>{if(t.now)return Z`<ha-spinner size="small"></ha-spinner>`;if(!t.step)return Z`<ha-svg-icon
          class="tq"
          .path=${"M12,20A8,8 0 0,1 4,12A8,8 0 0,1 12,4A8,8 0 0,1 20,12A8,8 0 0,1 12,20M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2Z"}
        ></ha-svg-icon>`;let e=t.step.status||(t.step.ok?"passed":"unconfirmed");return"passed"===e||"witnessed"===e?Z`<ha-svg-icon class="tok" .path=${"M12 2C6.5 2 2 6.5 2 12S6.5 22 12 22 22 17.5 22 12 17.5 2 12 2M10 17L5 12L6.41 10.59L10 14.17L17.59 6.58L19 8L10 17Z"}></ha-svg-icon>`:"failed"===e?Z`<ha-svg-icon
              class="tbad"
              .path=${"M12,2C17.53,2 22,6.47 22,12C22,17.53 17.53,22 12,22C6.47,22 2,17.53 2,12C2,6.47 6.47,2 12,2M15.59,7L12,10.59L8.41,7L7,8.41L10.59,12L7,15.59L8.41,17L12,13.41L15.59,17L17,15.59L13.41,12L17,8.41L15.59,7Z"}
            ></ha-svg-icon>`:Z`<ha-svg-icon
              class="tq amber"
              .path=${"M15.07,11.25L14.17,12.17C13.45,12.89 13,13.5 13,15H11V14.5C11,13.39 11.45,12.39 12.17,11.67L13.41,10.41C13.78,10.05 14,9.55 14,9C14,7.89 13.1,7 12,7A2,2 0 0,0 10,9H8A4,4 0 0,1 12,5A4,4 0 0,1 16,9C16,9.88 15.64,10.67 15.07,11.25M13,19H11V17H13M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12C22,6.47 17.5,2 12,2Z"}
            ></ha-svg-icon>`})(t)}</span>
                      <span class="rtext"
                        ><span class="rname">${t.alias}</span
                        ><span class="rline">${(t=>{if(t.now)return"Testing now";if(!t.step)return"Waiting";let e=t.step.status||(t.step.ok?"passed":"unconfirmed"),s=t.step.final?.error;return[tq._T_WORDS[e]||e,null!=t.step.seconds?`${t.step.seconds}s`:"","passed"!==e&&s?s:""].filter(t=>!!t).join(" · ")})(t)}</span></span
                      >
                    </div>`)}
              </div>`:Y}
        ${s&&e.asking?Z`<div class="task">
                <div class="taskq">${e.asking.question}</div>
                <div class="avchips tbtns">
                  <button class="avchip on" @click=${()=>this._tAnswer(!0)}>
                    Yes
                  </button>
                  <button class="avchip" @click=${()=>this._tAnswer(!1)}>
                    No
                  </button>
                </div>
              </div>`:Y}
        ${this._tErr?Z`<div class="averr">${this._tErr}</div>`:Y}
      </div>
      <ha-dialog-footer slot="footer">
        <ha-button
          slot="secondaryAction"
          appearance="plain"
          @click=${this._tClose}
        >
          ${this.hass.localize("ui.common.close")}
        </ha-button>
        <ha-button
          slot="primaryAction"
          .disabled=${!e||s||this._tBusy}
          @click=${this._tStart}
        >
          ${e&&"never_run"!==e.state?"Test again":"Start"}
        </ha-button>
      </ha-dialog-footer>
    </ha-dialog>`}async _core(t,e){let s=await this.hass.fetchWithAuth(`/api/proos/${t}`,{method:void 0===e?"GET":"POST",headers:{"Content-Type":"application/json"},body:void 0===e?void 0:JSON.stringify(e)}),i={};try{i=await s.json()}catch(t){i={}}if(!s.ok)throw Error(i.error||i.message||(502===s.status?"ProOS Core is not answering":`ProOS answered ${s.status}`));return i}async _avOpenDialog(){this._avOpen=!0,this._avRec=void 0,this._avError="",this._avEdit="";try{let t=((await this._core("project/preview",{})).areas||{})[this._areaId];if(!t){this._avRec={none:!0};return}let e={},s={...t.inputs||{}},i=t.candidates||{},a=t=>!!this.hass.states[t];if([i.display,...i.sources||[],...i.audio||[]].filter(Boolean).filter(a).forEach(t=>{e[t]="none"}),t.committed){t.display&&a(t.display)&&(e[t.display]="display"),(t.sources||[]).filter(a).forEach(t=>{e[t]="source"});let s=new Set([...t.speakers||[],...t.audio||[]].filter(a)),i=new Set(t.tvaudio&&a(t.tvaudio)?[t.tvaudio]:[]);new Set([...s,...i]).forEach(t=>{e[t]=i.has(t)?"both":"speaker"})}this._avPick=e,this._avInput=s,this._avRec=t}catch(t){this._avError=t.message||String(t),this._avRec={none:!0}}}_avGroup(t){let e=this._avRec?.candidates||{};return e.display===t||this._avRec?.display===t?"display":(e.sources||[]).includes(t)||(this._avRec?.sources||[]).includes(t)?"source":"audio"}_avInputs(){let t=this._avRec?.candidates?.display||this._avRec?.display,e=t&&this._avRec?.meta?.[t]?.discrete_inputs||[],s=(Array.isArray(e)?e:[]).map(t=>"string"==typeof t?t:t?.name).filter(Boolean);return s.length?s:["HDMI 1","HDMI 2","HDMI 3","HDMI 4"]}_renderAv(t){if(!this._avOpen)return Y;let e=this._avRec,i=Object.keys(this._avPick),a=t=>{let e=this.hass.states[t],s=this.hass.entities[t],i=s?.device_id?this.hass.devices[s.device_id]:void 0;return i?.name_by_user||i?.name||e?.attributes.friendly_name||t},r=t=>{let e=this._avPick[t]||"none",s=tq._ROLE_WORDS[e];return"source"===e?[s,this._avInput[t]||"pick its input"].join(" · "):s},l=t=>{let e=this._avGroup(t);return"display"===e?["display","none"]:"source"===e?["source","none"]:["speaker","both","none"]};return Z`<ha-dialog
      .open=${this._avOpen}
      header-title="AV Setup"
      header-subtitle=${t}
      @closed=${this._avClose}
    >
      <div class="avbody">
        ${!e?Z`<div class="avnote">Asking ProOS…</div>`:e.none||!i.length?Z`<div class="avnote">
                  ${this._avError||"ProOS found no AV devices in this room. Add a TV, a source or a speaker to the room first."}
                </div>`:Z`<div class="avnote avlead">
                    What each device does in this room.
                  </div>
                  <div class="list avlist">
                    ${i.map(t=>{let e=this._avGroup(t),i=this._avEdit===t;return Z`<div class="row avrow ${i?"open":""}">
                          <span class="ricon"
                            ><ha-svg-icon
                              .path=${"display"===e?n:"source"===e?s:o}
                            ></ha-svg-icon
                          ></span>
                          <span class="rtext"
                            ><span class="rname">${a(t)}</span
                            ><span class="rline">${r(t)}</span></span
                          >
                          <button
                            class="btn quiet small"
                            @click=${()=>this._avEdit=i?"":t}
                          >
                            ${i?"Done":"Change"}
                          </button>
                        </div>
                        <div class="avpick ${i?"open":""}">
                          <div class="avpick-in">
                            <div class="avchips">
                              ${l(t).map(e=>Z`<button
                                    class="avchip ${this._avPick[t]===e?"on":""}"
                                    @click=${()=>this._avPick={...this._avPick,[t]:e}}
                                  >
                                    ${tq._ROLE_WORDS[e]}
                                  </button>`)}
                            </div>
                            ${"source"===this._avPick[t]?Z`<div class="avsub">
                                      Its input on the display
                                    </div>
                                    <div class="avchips">
                                      ${this._avInputs().map(e=>Z`<button
                                            class="avchip ${this._avInput[t]===e?"on":""}"
                                            @click=${()=>this._avInput={...this._avInput,[t]:e}}
                                          >
                                            ${e}
                                          </button>`)}
                                    </div>`:Y}
                          </div>
                        </div>`})}
                  </div>
                  <div class="avnote">
                    Saving tells ProOS what each device does in this room.
                  </div>
                  ${this._avError?Z`<div class="averr">${this._avError}</div>`:Y}`}
      </div>
      <ha-dialog-footer slot="footer">
        <ha-button
          slot="secondaryAction"
          appearance="plain"
          @click=${this._avClose}
        >
          ${this.hass.localize("ui.common.cancel")}
        </ha-button>
        <ha-button
          slot="primaryAction"
          .disabled=${!e||!!e.none||!i.length||this._avBusy}
          @click=${this._avSave}
        >
          ${this.hass.localize("ui.common.save")}
        </ha-button>
      </ha-dialog-footer>
    </ha-dialog>`}_avClose(){this._avOpen=!1,this._avEdit=""}async _avSave(){let t=this._avRec;if(!t||t.none)return;let e=this._avPick,s=Object.keys(e).filter(t=>"display"===e[t]),i=Object.keys(e).filter(t=>"source"===e[t]),a=i.filter(t=>!this._avInput[t]);if(s.length>1){this._avError="A room has one display. Set the others to Not used.";return}if(a.length){this._avError="Pick the input each source uses on the display.",this._avEdit=a[0];return}let o=Object.keys(e).filter(t=>"both"===e[t]),n=Object.keys(e).filter(t=>"speaker"===e[t]||"both"===e[t]);if(o.length>1){this._avError="One device plays the TV's sound. Set the others to Speakers.";return}let r=s.length+i.length+o.length+n.length>0,l={};i.forEach(t=>{l[t]=this._avInput[t]}),this._avBusy=!0,this._avError="";try{let e=await this._core("project"),a={...e.areas||{}};a[this._areaId]={...t,display:s[0]||null,sources:i,inputs:l,tvaudio:o[0]||null,speakers:n,audio:[...n],committed:r},delete a[this._areaId].slots;let d=await this._core("project",{...e,areas:a});if(d.error)throw Error(d.error);this._avClose()}catch(t){this._avError=t.message||String(t)}finally{this._avBusy=!1}}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}_edit(){let t=this.hass.areas[this._areaId];t&&(0,ty.showAreaRegistryDetailDialog)(this,{entry:t,updateEntry:async e=>{await (0,tx.updateAreaRegistryEntry)(this.hass.callWS,t.area_id,e)}})}constructor(...t){super(...t),this.narrow=!1,this._cat=null,this._catAsked=!1,this._avOpen=!1,this._avPick={},this._avInput={},this._avEdit="",this._avBusy=!1,this._avError="",this._tOpen=!1,this._tErr="",this._tBusy=!1}}tq._T_WORDS={passed:"Passed",witnessed:"You saw it",failed:"Failed",unconfirmed:"Not confirmed"},tq._ROLE_WORDS={none:"Not used in this room",display:"Display",source:"Source",speaker:"Speakers",both:"TV audio and speakers"},tq.styles=[tR,p`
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
      .tbtns {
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
    `],t([tg({attribute:!1})],tq.prototype,"hass",void 0),t([tg({type:Boolean})],tq.prototype,"narrow",void 0),t([tg({attribute:!1})],tq.prototype,"areaId",void 0),t([tm()],tq.prototype,"_cat",void 0),t([tm()],tq.prototype,"_avOpen",void 0),t([tm()],tq.prototype,"_avRec",void 0),t([tm()],tq.prototype,"_avPick",void 0),t([tm()],tq.prototype,"_avInput",void 0),t([tm()],tq.prototype,"_avEdit",void 0),t([tm()],tq.prototype,"_avBusy",void 0),t([tm()],tq.prototype,"_avError",void 0),t([tm()],tq.prototype,"_tOpen",void 0),t([tm()],tq.prototype,"_tRun",void 0),t([tm()],tq.prototype,"_tErr",void 0),t([tm()],tq.prototype,"_tBusy",void 0),tq=t([tv("proos-room")],tq);let tF="conversation.proos_assist";class tK extends tc{connectedCallback(){super.connectedCallback();let t=document.querySelector("home-assistant")?.shadowRoot?.querySelector("home-assistant-main")?.shadowRoot;if(t&&!t.getElementById("proos-assist-own-bar")){let e=document.createElement("style");e.id="proos-assist-own-bar",e.textContent=".pro-assist,.pro-assist-fade{display:none!important}",t.appendChild(e)}}disconnectedCallback(){super.disconnectedCallback(),document.querySelector("home-assistant")?.shadowRoot?.querySelector("home-assistant-main")?.shadowRoot?.getElementById("proos-assist-own-bar")?.remove()}updated(){document.title="Assist – ProOS",this._chat&&(this._chat.scrollTop=this._chat.scrollHeight)}render(){if(!this.hass)return Y;let t=!!this.hass.states[tF];return Z`<div class="page">
      <div class="top"></div>
      <div class="titlerow">
        <div>
          <h1>Assist</h1>
          <div class="sub">${t?"Ask about this home, or ask it to do something":"ProOS Assist is starting on this home"}</div>
        </div>
      </div>
      <div class="chat">
        ${this._lines.length?this._lines.map(t=>Z`<div class=${t.who}>${t.text}</div>`):Z`<div class="hint">Try “What’s on in the Family Room?” or “Why didn’t the TV come on?”</div>`}
        ${this._busy?Z`<div class="it thinking">…</div>`:Y}
      </div>
      <form class="askbar" @submit=${this._send}>
        <input id="ask" autocomplete="off" placeholder="Ask Assist anything…" ?disabled=${this._busy||!t} />
        <button type="submit" class="ib" title="Send" ?disabled=${this._busy||!t}><ha-svg-icon .path=${"M2,21L23,12L2,3V10L17,12L2,14V21Z"}></ha-svg-icon></button>
        <button type="button" class="ib" title="Speak" @click=${this._voice} ?disabled=${!t}>
          <ha-svg-icon .path=${"M12,2A3,3 0 0,1 15,5V11A3,3 0 0,1 12,14A3,3 0 0,1 9,11V5A3,3 0 0,1 12,2M19,11C19,14.53 16.39,17.44 13,17.93V21H11V17.93C7.61,17.44 5,14.53 5,11H7A5,5 0 0,0 12,16A5,5 0 0,0 17,11H19Z"}></ha-svg-icon>
        </button>
      </form>
    </div>`}async _send(t){t.preventDefault();let e=(this._ask?.value||"").trim();if(e&&!this._busy){this._ask.value="",this._lines=[...this._lines,{who:"me",text:e}],this._busy=!0;try{let t=await this.hass.callWS({type:"conversation/process",text:e,conversation_id:this._conversationId,language:this.hass.language,agent_id:tF});this._conversationId=t?.conversation_id||this._conversationId;let s=t?.response?.speech?.plain?.speech||"";this._lines=[...this._lines,{who:s?"it":"err",text:s||"Assist gave no answer."}]}catch(t){this._lines=[...this._lines,{who:"err",text:t?.message||"Assist could not be reached."}]}finally{this._busy=!1,this._ask?.focus()}}}_voice(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"preferred",start_listening:!0})}constructor(...t){super(...t),this.narrow=!1,this._lines=[],this._busy=!1,this._conversationId=null}}tK.styles=[tR,p`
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
      .ib:disabled {
        opacity: 0.35;
        cursor: default;
      }
    `],t([tg({attribute:!1})],tK.prototype,"hass",void 0),t([tg({type:Boolean})],tK.prototype,"narrow",void 0),t([tm()],tK.prototype,"_lines",void 0),t([tm()],tK.prototype,"_busy",void 0),t([tf("#ask")],tK.prototype,"_ask",void 0),t([tf(".chat")],tK.prototype,"_chat",void 0),tK=t([tv("proos-assist")],tK);let tZ={trial:"Trial",active:"Active",ended:"Trial ended",suspended:"Suspended"};class tG extends tc{connectedCallback(){super.connectedCallback(),this._load(),this._timer=window.setInterval(()=>this._load(),2e4)}willUpdate(){this.hass&&!this._first&&(this._first=!0,this._load())}disconnectedCallback(){super.disconnectedCallback(),this._timer&&window.clearInterval(this._timer)}updated(){document.title="ProOS Connect – ProOS"}async _load(){if(this.hass)try{let t=await this.hass.fetchWithAuth("/api/proos/connect"),e=await t.json().catch(()=>({}));if(!t.ok||e.error)throw Error(e.error||`ProOS Core answered ${t.status}`);this._r=e,this._err=void 0}catch(t){this._err=t?.message||"ProOS Core did not answer"}}render(){let t;if(!this.hass)return Y;let e=this._r,s=e?.status==="approved",i=e&&!s&&("pending"===e.status||"pending"===e.enroll),a=e?.remote?.line,o=e?.remote?.app_url||"",n=e?.plan?tZ[e.plan]||e.plan:"",r=e?.trial_ends?new Date(1e3*e.trial_ends):void 0,l=r?Math.max(0,Math.ceil((r.getTime()-Date.now())/864e5)):void 0;return Z`<div class="page">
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
      ${(t=(0,tE.proSectionTabs)(window.location.pathname))&&t.length?Z`<div class="tabs">${t.map(t=>Z`<a class=${t.on?"on":""} href=${t.href}>${t.label}</a>`)}</div>`:Y}
      ${this._err&&!e?Z`<div class="list"><div class="empty">${this._err}</div></div>`:Y}
      ${!e&&!this._err?Z`<div class="list"><div class="empty">Reading…</div></div>`:Y}
      ${e?Z`<div class="head">This Home</div>
            <div class="list">
              <div class="row">
                <span class="ricon ${s?"green":i?"amber":"red"}"
                  ><ha-svg-icon .path=${s?"M13 19C13 19.34 13.04 19.67 13.09 20H6.5C5 20 3.69 19.5 2.61 18.43C1.54 17.38 1 16.09 1 14.58C1 13.28 1.39 12.12 2.17 11.1S4 9.43 5.25 9.15C5.67 7.62 6.5 6.38 7.75 5.43S10.42 4 12 4C13.95 4 15.6 4.68 16.96 6.04C18.32 7.4 19 9.05 19 11C20.15 11.13 21.1 11.63 21.86 12.5C22.37 13.07 22.7 13.71 22.86 14.42C21.82 13.54 20.5 13 19 13C18.89 13 18.79 13 18.68 13C18.62 13 18.56 13 18.5 13H17V11C17 9.62 16.5 8.44 15.54 7.46C14.56 6.5 13.38 6 12 6S9.44 6.5 8.46 7.46C7.5 8.44 7 9.62 7 11H6.5C5.53 11 4.71 11.34 4.03 12.03C3.34 12.71 3 13.53 3 14.5S3.34 16.29 4.03 17C4.71 17.66 5.53 18 6.5 18H13.09C13.04 18.33 13 18.66 13 19M17.75 19.43L16.16 17.84L15 19L17.75 22L22.5 17.25L21.34 15.84L17.75 19.43Z":"M19.8 22.6L17.15 20H6.5Q4.2 20 2.6 18.4T1 14.5Q1 12.58 2.19 11.08 3.38 9.57 5.25 9.15 5.33 8.95 5.4 8.76 5.5 8.57 5.55 8.35L1.4 4.2L2.8 2.8L21.2 21.2M6.5 18H15.15L7.1 9.95Q7.05 10.23 7.03 10.5 7 10.73 7 11H6.5Q5.05 11 4.03 12.03 3 13.05 3 14.5 3 15.95 4.03 17 5.05 18 6.5 18M11.13 14M21.6 18.75L20.15 17.35Q20.58 17 20.79 16.54 21 16.08 21 15.5 21 14.45 20.27 13.73 19.55 13 18.5 13H17V11Q17 8.93 15.54 7.46 14.08 6 12 6 11.33 6 10.7 6.16 10.07 6.33 9.5 6.68L8.05 5.23Q8.93 4.63 9.91 4.31 10.9 4 12 4 14.93 4 16.96 6.04 19 8.07 19 11 20.73 11.2 21.86 12.5 23 13.78 23 15.5 23 16.5 22.63 17.31 22.25 18.15 21.6 18.75M14.83 12.03Z"}></ha-svg-icon
                ></span>
                <span class="rtext"
                  ><span class="rname">${s?"Linked to ProOS Connect":i?"Waiting for ProOS Connect":"Not linked"}</span
                  ><span class="rline">${e.name||""}${e.box_id?Z` · ${e.box_id}`:Y}${!s&&e.why?Z` · ${e.why}`:Y}</span></span
                >
                <span class="chip ${s?"green":"amber"}">${s?"Linked":"Not Linked"}</span>
              </div>
              ${n?Z`<div class="row">
                    <span class="ricon ${"ended"===e.plan||"suspended"===e.plan?"red":"blue"}"
                      ><ha-svg-icon .path=${"M18 22H6V16L10 12L6 8V2H18V8L14 12L18 16M8 7.5L12 11.5L16 7.5V4H8M12 12.5L8 16.5V20H16V16.5M14 18H10V17.2L12 15.2L14 17.2Z"}></ha-svg-icon
                    ></span>
                    <span class="rtext"
                      ><span class="rname">${n}</span
                      ><span class="rline"
                        >${"trial"===e.plan&&r?`Ends ${r.toLocaleDateString(void 0,{day:"numeric",month:"long",year:"numeric"})} \xb7 ${l} ${1===l?"day":"days"} left`:"ended"===e.plan?"Remote access is closed. The home still works at home.":""}</span
                      ></span
                    >
                  </div>`:Y}
            </div>
            <div class="head">Remote Access</div>
            <div class="list">
              <div class="row">
                <span class="ricon ${"open"===a?"green":"amber"}"><ha-svg-icon .path=${"M17.9,17.39C17.64,16.59 16.89,16 16,16H15V13A1,1 0 0,0 14,12H8V10H10A1,1 0 0,0 11,9V7H13A2,2 0 0,0 15,5V4.59C17.93,5.77 20,8.64 20,12C20,14.08 19.2,15.97 17.9,17.39M11,19.93C7.05,19.44 4,16.08 4,12C4,11.38 4.08,10.78 4.21,10.21L9,15V16A2,2 0 0,0 11,18M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2Z"}></ha-svg-icon></span>
                <span class="rtext"
                  ><span class="rname">${"open"===a?"On":s?"Connecting…":"Off"}</span
                  ><span class="rline wrap">${"open"===a&&o?o:s?"The line to ProOS Connect is opening.":"Opens once this home is linked."}</span></span
                >
                ${"open"===a&&o?Z`<button class="btn small quiet" @click=${()=>this._copy(o)}>
                      <ha-svg-icon .path=${"M19,21H8V7H19M19,5H8A2,2 0 0,0 6,7V21A2,2 0 0,0 8,23H19A2,2 0 0,0 21,21V7A2,2 0 0,0 19,5M16,1H4A2,2 0 0,0 2,3V17H4V3H16V1Z"}></ha-svg-icon> ${this._copied?"Copied":"Copy"}
                    </button>`:Y}
              </div>
            </div>
            <div class="foot">Read ${e.at?new Date(1e3*e.at).toLocaleTimeString():"—"} · refreshed every 20 seconds</div>`:Y}
    </div>`}async _copy(t){try{await navigator.clipboard.writeText(t),this._copied=!0,window.setTimeout(()=>{this._copied=!1},2e3)}catch(t){}}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._copied=!1,this._first=!1}}tG.styles=[tR,p`
      .foot {
        margin-top: 14px;
        color: var(--secondary-text-color);
        font-size: 13px;
      }
      .btn ha-svg-icon {
        --mdc-icon-size: 16px;
        margin-inline-end: 4px;
      }
    `],t([tg({attribute:!1})],tG.prototype,"hass",void 0),t([tg({type:Boolean})],tG.prototype,"narrow",void 0),t([tm()],tG.prototype,"_r",void 0),t([tm()],tG.prototype,"_err",void 0),t([tm()],tG.prototype,"_copied",void 0),tG=t([tv("proos-connect")],tG);let tY=window.__proosKit["common/dom/fire_event"],tJ=window.__proosKit["data/config_entries"],tQ=window.__proosKit["data/device/device_registry"],tX=window.__proosKit["data/integration"],t1=window.__proosKit["util/brands-url"],t0=window.__proosKit["panels/config/devices/device-registry-detail/show-dialog-device-registry-detail"];class t2 extends tc{get _deviceId(){return decodeURIComponent(window.location.pathname.split("/proos-device/")[1]||"").replace(/\/.*$/,"")}willUpdate(){let t=this._deviceId;this.hass&&this._asked!==t&&this.hass.devices[t]&&(this._asked=t,this._load(t))}updated(){let t=this.hass?.devices[this._deviceId];t&&(document.title=`${t.name_by_user||t.name} – ProOS`)}async _load(t){let e=this.hass.devices[t],[s,i,a]=await Promise.all([(0,tJ.getConfigEntries)(this.hass),this.hass.callWS({type:"config/entity_registry/list"}),this.hass.callWS({type:"history/history_during_period",start_time:new Date(Date.now()-1728e5).toISOString(),entity_ids:this._activityIds(t),minimal_response:!0,no_attributes:!0,significant_changes_only:!0}).catch(()=>({}))]),o=e.primary_config_entry||e.config_entries[0];this._entry=s.find(t=>t.entry_id===o),this._entry&&this.hass.loadBackendTranslation("title",[this._entry.domain]),this._disabled=i.filter(e=>e.device_id===t&&e.disabled_by).map(t=>({entity_id:t.entity_id,name:t.name||t.original_name||t.entity_id}));let n=t=>this._short(String(this.hass.states[t]?.attributes.friendly_name||t)),r=t=>t.charAt(0).toUpperCase()+t.slice(1).replace(/_/g," "),l=[];for(let[t,e]of Object.entries(a)){let s=[];for(let t=0;t<e.length;t++){let i=e[t],a=e[t+1],o=s[s.length-1];if("unavailable"===i.s&&a&&a.lu-i.lu<120&&o&&a.s===o.s){t++;continue}o&&o.s===i.s||s.push(i)}for(let e of s.slice(1))l.push({when:1e3*e.lu,name:n(t),state:r(e.s)})}l.sort((t,e)=>e.when-t.when),this._activity=l.slice(0,10)}_activityIds(t){let e=Object.values(this.hass.entities).filter(e=>e.device_id===t),s=e.filter(t=>!t.entity_category);return(s.length?s:e).map(t=>t.entity_id)}_short(t){let e=this.hass.devices[this._deviceId],s=e&&(e.name_by_user||e.name)||"";return s&&t.startsWith(s)&&t.length>s.length?t.slice(s.length).trim():t}_parts(){let t=this._deviceId;return Object.values(this.hass.entities).filter(e=>e.device_id===t&&this.hass.states[e.entity_id]).map(t=>{let e=this.hass.states[t.entity_id],s=t.entity_id.split(".")[0],i=t.entity_category?"diagnostic":["sensor","binary_sensor"].includes(s)?"sensors":"controls";return{id:t.entity_id,name:this._short(String(e.attributes.friendly_name||t.entity_id)),kind:s.replace("_"," "),state:this.hass.formatEntityState(e),on:["on","playing","open","home"].includes(e.state),group:i}}).sort((t,e)=>t.name.localeCompare(e.name))}render(){if(!this.hass)return Y;let t=this.hass.devices[this._deviceId];if(!t)return Z`<div class="page"><div class="top"><a class="pill" href="/config/devices/dashboard">‹ Devices</a></div><h1>Device not found</h1></div>`;let e=this._parts(),s=t=>e.filter(e=>e.group===t),a=e.length>0&&e.filter(t=>"diagnostic"!==t.group).every(t=>"unavailable"===this.hass.states[t.id].state),o=this._entry?.domain,n=o?(0,tX.domainToName)(this.hass.localize,o):"",r=t.area_id?this.hass.areas[t.area_id]?.name:void 0,l=(t,e)=>{let i=s(t);return i.length&&("all"===this._filter||this._filter===t)?Z`<div class="card">
        <div class="chead"><span>${e}</span><span class="n">${i.length}</span></div>
        ${i.map(t=>Z`<a class="part" href="#" @click=${e=>this._more(e,t.id)}>
            <span class="pt"><span class="pn">${t.name}</span><span class="pk">${t.kind}</span></span>
            <span class="chip ${t.on?"green":""}">${t.state}</span>
          </a>`)}
      </div>`:Y},d=new Map;for(let t of this._activity){let e=new Date(t.when),s=new Date,i=new Date(Date.now()-864e5),a=e.toDateString()===s.toDateString()?"Today":e.toDateString()===i.toDateString()?"Yesterday":e.toLocaleDateString([],{weekday:"long"});d.set(a,[...d.get(a)||[],t])}return Z`<div class="page">
      <div class="top">
        ${o?Z`<a class="pill" href=${`/config/integrations/integration/${o}`}>‹ ${n}</a>`:Z`<a class="pill" href="/config/devices/dashboard">‹ Devices</a>`}
        <button class="assist" @click=${this._assist}>${this.hass.localize("ui.dialogs.voice_command.how_can_i_help")}</button>
      </div>
      <h1>${t.name_by_user||t.name}</h1>
      <div class="info">
        ${o?Z`<span class="logo"><img alt="" src=${(0,t1.brandsUrl)({domain:o,type:"icon",darkOptimized:!0},this.hass.auth.data.hassUrl)} crossorigin="anonymous" referrerpolicy="no-referrer" /></span>`:Y}
        <span class="who"><span class="mk">${[t.manufacturer,t.model].filter(Boolean).join(" ")}</span><span class="it">${n}${r?` \xb7 ${r}`:""}</span></span>
        ${t.sw_version?Z`<span class="fw"><span class="fl">Firmware</span><span class="fv">${t.sw_version}</span></span>`:Y}
        <span class="grow"></span>
        <span class="chip ${a?"red":"green"}">${a?"Unavailable":"Connected"}</span>
        <button class="btn quiet small" @click=${this._editDevice}>${r?"Move Room":"Add to Room"}</button>
        <button class="btn quiet small" @click=${this._editDevice}>Rename</button>
        <button class="btn quiet small" @click=${()=>(0,tS.navigate)(`/config/devices/device/${t.id}`)}>Full Details</button>
      </div>
      <div class="filters">
        ${[["all","All",e.length],["controls","Controls",s("controls").length],["sensors","Sensors",s("sensors").length],["diagnostic","Diagnostic",s("diagnostic").length],["off","Off",this._disabled.length]].map(([t,e,s])=>Z`<button class="f ${this._filter===t?"on":""}" @click=${()=>this._filter=t}>${e}${"all"===t?Y:Z` <span>${s}</span>`}</button>`)}
      </div>
      <div class="cols">
        <div>
          ${l("controls","Controls")} ${l("sensors","Sensors")} ${l("diagnostic","Diagnostic")}
          ${"off"===this._filter?Z`<div class="card">
                <div class="chead"><span>Off</span><span class="n">${this._disabled.length}</span></div>
                ${this._disabled.length?this._disabled.map(t=>Z`<div class="part"><span class="pt"><span class="pn">${this._short(t.name)}</span><span class="pk">turned off</span></span></div>`):Z`<div class="empty">Nothing is turned off.</div>`}
              </div>`:Y}
        </div>
        <div>
          <div class="card">
            <div class="chead"><span>Activity</span><span class="live">● LIVE</span></div>
            ${this._activity.length?[...d.entries()].map(([t,e])=>Z`<div class="day">${t}</div>
                    ${e.map(t=>Z`<div class="act">
                        <span class="pt"><span class="pn">${t.name}</span><span class="pk">${new Date(t.when).toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"})}</span></span>
                        <span class="as">${t.state}</span>
                      </div>`)}`):Z`<div class="empty">Nothing in the last two days.</div>`}
          </div>
          <a class="card link" href=${`/config/devices/device/${t.id}`}>
            <span class="pt"><span class="pn">Full Details</span><span class="pk plain">Every setting for this device</span></span>
            <ha-svg-icon class="chev" .path=${i}></ha-svg-icon>
          </a>
        </div>
      </div>
    </div>`}_more(t,e){t.preventDefault(),(0,tY.fireEvent)(this,"hass-more-info",{entityId:e})}_editDevice(){let t=this.hass.devices[this._deviceId];t&&(0,t0.showDeviceRegistryDetailDialog)(this,{device:t,updateEntry:async e=>{await (0,tQ.updateDeviceRegistryEntry)(this.hass.callWS,t.id,e)}})}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}constructor(...t){super(...t),this.narrow=!1,this._filter="all",this._disabled=[],this._activity=[],this._asked=""}}t2.styles=[tR,p`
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
    `],t([tg({attribute:!1})],t2.prototype,"hass",void 0),t([tg({type:Boolean})],t2.prototype,"narrow",void 0),t([tm()],t2.prototype,"_filter",void 0),t([tm()],t2.prototype,"_entry",void 0),t([tm()],t2.prototype,"_disabled",void 0),t([tm()],t2.prototype,"_activity",void 0),t2=t([tv("proos-device")],t2);class t5 extends tc{updated(){document.title="ProOS Help – ProOS"}render(){if(!this.hass)return Y;let t=(new URLSearchParams(window.location.search).get("topic")||"").replace(/^\/(docs|integrations)\//,"").replace(/[#?].*$/,"").replace(/[/_-]+/g," ").trim();return Z`<div class="page">
      <div class="top"><a class="pill" href="#" @click=${this._back}>‹ Back</a></div>
      <div class="titlerow">
        <div>
          <h1>ProOS Help</h1>
          ${t?Z`<div class="sub">Topic: ${t}</div>`:Y}
        </div>
      </div>
      <div class="card">
        <p>Ask Assist about this. It knows this system and can explain or check it for you.</p>
        <button @click=${this._assist}>Ask Assist</button>
        <p class="small">For anything else, contact your ProOS installer.</p>
      </div>
    </div>`}_assist(){(0,tb.showVoiceCommandDialog)(this,this.hass,{pipeline_id:"last_used"})}_back(t){t.preventDefault(),history.back()}constructor(...t){super(...t),this.narrow=!1}}t5.styles=[tR,p`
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
  `],t([tg({attribute:!1})],t5.prototype,"hass",void 0),t([tg({type:Boolean})],t5.prototype,"narrow",void 0),t5=t([tv("proos-help")],t5);let t4=window.__proosKit["data/image_upload"],t3=async(t,e,s)=>{let i=await t.fetchWithAuth(`/api/proos/${e}`,{method:void 0===s?"GET":"POST",headers:{"Content-Type":"application/json"},body:void 0===s?void 0:JSON.stringify(s)}),a={};try{a=await i.json()}catch(t){a={}}if(!i.ok)throw Error(a.error||`ProOS answered ${i.status}`);return a};class t6 extends tc{updated(t){this.instant&&t.has("_staged")&&this._staged&&!this._busy&&this._save();let e=`${this.kind}|${this.name}`;this.hass&&e!==this._openedFor&&(this._openedFor=e,this._opening())}get _shown(){return this._staged?this._staged.url:this.value||this._fallback}render(){let t=this._shown;return Z`
      <div class="lbl">Background</div>
      <div
        class="prev ${t?"has":""}"
        style=${t?`background-image:url('${t}')`:""}
      >
        ${t?Y:Z`<span class="none">No image</span>`}
        ${this._making?Z`<div class="making">Creating your picture…</div>`:Y}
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
        ${this._tiles.map(t=>Z`<button
              class="tile ${t.made?"made":""}"
              style="background-image:url('${t.thumb}')"
              @click=${()=>this._pick(t)}
            >
              ${t.label?Z`<span>${t.label}</span>`:Y}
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
    `}async _opening(){try{let t="scene"===this.kind?"scenes/art/styles":"rooms/art/styles",e=await t3(this.hass,`${t}?name=${encodeURIComponent(this.name||"")}`);if(this._tiles=this._openingTiles(e),"scene"===this.kind)this._fallback=e.styles&&e.styles[0]||null;else if("area"===this.kind)try{let t=await t3(this.hass,"rooms/photos"),e=String(this.name||"").toLowerCase().replace(/[^a-z0-9 ]+/g," "),s=null;for(let i of t.catalog||[])for(let t of i.keywords||[])!s&&t&&e.includes(t)&&(s=i.url);this._fallback=s||t.default||null}catch(t){this._fallback=null}!1===e.can_generate&&(this._note="No image key set — Find will show pictures and a matched style.")}catch(t){this._tiles=[],this._note="Core did not answer."}}_openingTiles(t){let e=(Array.isArray(t&&t.in_use)?t.in_use:[]).filter(t=>t&&t.url).slice(0,12),s={};e.forEach(t=>{s[String(t.url).split("?")[0]]=1});let i=(t&&t.styles||[]).filter(t=>!s[String(t).split("?")[0]]);return[...e.map(t=>{let e;return{thumb:String((e=t.thumb||t.url)||"").startsWith("/photo/")?`/api/proos${e}`:String(e||""),url:t.url}}),...i.map(t=>({thumb:t,url:t}))]}async _find(){let t=this._words.trim();if(!t){this._note="Type what you are looking for first — anything: a room, a view, a car.";return}let e=++this._tok;this._picked=!1,this._make(t,e),this._finding=!0;try{let s=await t3(this.hass,`photos/search?q=${encodeURIComponent(t)}`);if(e!==this._tok)return;let i=this._tiles.filter(t=>t.made),a=(s.photos||[]).map(t=>({thumb:t.thumb||t.url,url:t.url})),o=this._openingTiles({in_use:s.in_use||[],styles:[]}),n={};this._tiles=[...i,...a,...o].filter(t=>{let e=String(t.url).split("?")[0];return!n[e]&&(n[e]=1,!0)}),i.length||(this._note=a.length?"Tap one, then Save — or wait for the picture being created for you.":"Your picture is being created.")}catch(t){this._note=t.message}this._finding=!1}async _make(t,e){this._making=!0;try{let s,i=await t3(this.hass,"scene"===this.kind?"scenes/art":"rooms/art",{name:this.name||t,describe:t});if(e!==this._tok)return;let a=null;if(i.b64){let t=atob(i.b64),e=new Uint8Array(t.length);for(let s=0;s<t.length;s++)e[s]=t.charCodeAt(s);s=new Blob([e],{type:"image/png"});let o=URL.createObjectURL(s);a={thumb:o,url:o,made:!0,label:"Created for You"}}else i.url&&(a={thumb:i.url,url:i.url,made:!0,label:"Matched Style"});if(!a){this._note="Couldn't create a picture this time — pick one below, or try other words.";return}a.blob=s,this._tiles=[a,...this._tiles.filter(t=>!t.made)],this._picked||(this._staged={url:a.url,blob:s},this._note=i.b64?"Created for you — press Save to apply it.":"No image key — applied a matched style. Press Save to keep it.")}catch(t){e===this._tok&&(this._note="Couldn't create a picture this time — pick one below, or try other words.")}finally{e===this._tok&&(this._making=!1)}}_pick(t){this._picked=!0,this._staged={url:t.url,blob:t.blob},this._note=t.made?"Created for you — press Save to apply it.":"Press Save to keep it."}_useMyOwn(){let t=document.createElement("input");t.type="file",t.accept="image/*",t.onchange=()=>{let e=t.files?.[0];e&&(this._picked=!0,this._staged={url:URL.createObjectURL(e),blob:e},this._note="Your own picture — press Save to keep it.")},t.click()}_remove(){this._picked=!0,this._staged={url:null},this._note="Press Save to remove the picture."}_cancel(){this._staged=null,this._note=""}async _save(){let t=this._staged;if(t){this._busy=!0;try{let e=null;if(t.url){let s=t.blob||await (await fetch(t.url)).blob(),i=new File([s],`${this.name||this.kind}.jpg`,{type:s.type||"image/jpeg"}),a=await (0,t4.createImage)(this.hass.fetchWithAuth,this.hass.localize,i);e=`${t4.URL_PREFIX}${a.id}/original`}this.value=e,this._staged=null,this._note=this.instant?e?"Press Save to keep it.":"Press Save to remove the picture.":e?"Saved.":"Picture removed.",(0,tY.fireEvent)(this,"change"),(0,tY.fireEvent)(this,"value-changed",{value:e})}catch(t){this._note=`Couldn't keep that picture: ${t.message}`}this._busy=!1}}constructor(...t){super(...t),this.kind="area",this.name="",this.value=null,this.instant=!1,this._fallback=null,this._staged=null,this._words="",this._tiles=[],this._making=!1,this._finding=!1,this._note="",this._busy=!1,this._tok=0,this._picked=!1,this._openedFor=""}}t6.styles=p`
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
  `,t([tg({attribute:!1})],t6.prototype,"hass",void 0),t([tg()],t6.prototype,"kind",void 0),t([tg()],t6.prototype,"name",void 0),t([tg()],t6.prototype,"value",void 0),t([tg({type:Boolean})],t6.prototype,"instant",void 0),t([tm()],t6.prototype,"_fallback",void 0),t([tm()],t6.prototype,"_staged",void 0),t([tm()],t6.prototype,"_words",void 0),t([tm()],t6.prototype,"_tiles",void 0),t([tm()],t6.prototype,"_making",void 0),t([tm()],t6.prototype,"_finding",void 0),t([tm()],t6.prototype,"_note",void 0),t([tm()],t6.prototype,"_busy",void 0),t6=t([tv("proos-picture-field")],t6)})();