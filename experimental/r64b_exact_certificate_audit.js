// Independent exact integer certificate audit. Run: node experimental/r64b_exact_certificate_audit.js
function audit() {
  let seed=64190403, checks={cases:0,feasible_subsets:0,membership_checks:0,nonempty_checks:0,reference_enclosures:0,flag_checks:0,certified_flags:0}, min=(a,b)=>a[0]*b[1]<=b[0]*a[1]?a:b, max=(a,b)=>a[0]*b[1]>=b[0]*a[1]?a:b;
  const rnd=n=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed%n};
  const assert=(x,why)=>{if(!x)throw Error(why)};
  function run(A,U,y){
    const J=A.length, idx=A.map((_,i)=>i), F=[], floor=19*Math.max(...A);
    for(let s=1;s<(1<<J);s++){
      const I=idx.filter(i=>s&(1<<i)), O=idx.filter(i=>!(s&(1<<i)));
      // Enumerate possible lists with an explicitly chosen maximizing candidate.
      const strict=O.length?20*Math.max(...O.map(i=>A[i])):-Infinity;
      if(I.some(r=>{const cap=Math.min(19*U[r],...I.map(i=>20*U[i]));return cap>=floor&&cap>strict}))F.push(I);
    }
    assert(F.length>0,"empty feasible family");
    checks.cases++;checks.feasible_subsets+=F.length;
    const necessary=idx.map(i=>20*A[i]>=19*Math.max(...idx.filter(j=>j!==i).map(j=>U[j])));
    const excluded=idx.map(i=>20*U[i]<19*Math.max(...idx.filter(j=>j!==i).map(j=>A[j])));
    for(const i of idx){
      assert(necessary[i]===F.every(s=>s.includes(i)),"necessary membership");
      assert(excluded[i]===F.every(s=>!s.includes(i)),"excluded membership");
      checks.membership_checks+=2;
      const noEmpty=20*Math.max(...idx.filter(j=>j!==i).map(j=>A[j]))>=19*U[i];
      assert(noEmpty===F.every(s=>s.some(j=>j!==i)),"nonempty certificate");
      checks.nonempty_checks++;
      if(!noEmpty)continue;
      const I=idx.filter(j=>j!==i&&necessary[j]), P=idx.filter(j=>j!==i&&!excluded[j]&&!necessary[j]);
      let lo,hi;
      if(I.length){
        const total=I.reduce((v,j)=>v+y[j],0);lo=hi=[total,I.length];
        for(const asc of [true,false]){
          let v=total,n=I.length;
          for(const j of [...P].sort((j,k)=>asc?y[j]-y[k]:y[k]-y[j])){
            v+=y[j];n++;if(asc)lo=min(lo,[v,n]);else hi=max(hi,[v,n]);
          }
        }
      } else {
        assert(P.length>0,"no possible peer");
        lo=[Math.min(...P.map(j=>y[j])),1];hi=[Math.max(...P.map(j=>y[j])),1];
      }
      for(const s of F){
        const p=s.filter(j=>j!==i),r=[p.reduce((v,j)=>v+y[j],0),p.length];
        assert(lo[0]*r[1]<=r[0]*lo[1]&&r[0]*hi[1]<=hi[0]*r[1],"reference enclosure");
        checks.reference_enclosures++;
        if(lo[0]<=0)continue;
        for(const [num,den] of [[19,20],[9,10]]){
          const below=den*y[i]*lo[1]<num*lo[0],above=den*y[i]*hi[1]>=num*hi[0];
          const truth=den*y[i]*r[1]<num*r[0];
          assert(!below||truth,"false below");
          assert(!above||!truth,"false not-below");
          checks.flag_checks++;if(below||above)checks.certified_flags++;
        }
      }
    }
  }
  run([20,19],[20,19],[95,100]);run([20,18],[20,18],[95,100]);run([0,0],[Infinity,Infinity],[0,0]);run([0,0],[0,0],[10,0]);run([20,19,0],[20,Infinity,0],[95,100,10]);
  for(let t=0;t<1200;t++){
    const J=2+rnd(6),A=Array.from({length:J},()=>rnd(101)),U=A.map(a=>{let p=rnd(4);return p===0?Infinity:p===1?a+rnd(101):a}),y=A.map(()=>rnd(121));run(A,U,y)
  }
  return {status:"PASS",seed:64190403,...checks,scope:"Exact integer cross-products; all feasible shortlist subsets for each synthetic interval case. Includes finite, infinite and exact endpoints; this checks the algebra, not physical evidence or independent field validation."};
}
console.log(JSON.stringify(audit(), null, 2));
